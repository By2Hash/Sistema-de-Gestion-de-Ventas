import streamlit as st
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials
from datetime import datetime
from zoneinfo import ZoneInfo  # <-- Agregado para la zona horaria
import streamlit_authenticator as stauth

# Configuración de página
st.set_page_config(page_title="Kiosco App", page_icon="🛒", layout="centered")

# --- 1. CONFIGURACIÓN DE AUTENTICACIÓN ---
credentials = st.secrets["credentials"].to_dict()

authenticator = stauth.Authenticate(
    credentials,
    "kiosco_cookie_name",
    "kiosco_signature_key",
    cookie_expiry_days=30
)

# Renderizar módulo de Login
authenticator.login()

if st.session_state["authentication_status"] is False:
    st.error("Usuario o contraseña incorrectos.")
    
    with st.expander("🔑 ¿Olvidaste tu contraseña?"):
        usuario_recup = st.text_input("Usuario:")
        pin_ingresado = st.text_input("PIN Maestro de Recuperación:", type="password")
        nueva_clave = st.text_input("Nueva Contraseña:", type="password")
        if st.button("Restablecer Contraseña"):
            if pin_ingresado == st.secrets["credentials"]["pin_recuperacion"]:
                st.success(f"Solicitud aceptada. Contacta al Admin para actualizar la clave del usuario '{usuario_recup}'.")
            else:
                st.error("PIN Maestro incorrecto.")

elif st.session_state["authentication_status"] is None:
    st.info("Por favor ingresa tu usuario y contraseña para continuar.")

# --- 2. APLICACIÓN PRINCIPAL (USUARIOS AUTENTICADOS) ---
elif st.session_state["authentication_status"]:
    
    # Barra lateral con información del usuario y Logout
    st.sidebar.write(f"Bienvenido, **{st.session_state['name']}**")
    authenticator.logout("Cerrar Sesión", "sidebar")
    
    # Rol del usuario actual
    usuario_actual = st.session_state["username"]
    rol_actual = credentials["usernames"][usuario_actual].get("role", "user")

    # Conexión a Google Sheets
    @st.cache_resource
    def conectar_sheets():
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        creds = Credentials.from_service_account_info(
            st.secrets["gcp_service_account"], 
            scopes=scopes
        )
        client = gspread.authorize(creds)
        sheet = client.open_by_key("1s0C6CZ4x3ZuLHCn3hx0TG6N5GbDLuvE-aW44kqZ8VtU").sheet1
        return sheet

    try:
        sheet = conectar_sheets()
    except Exception as error:
        st.error(f"Error al conectar con Google Sheets: {error}")
        st.stop()

    # Pestañas principales para todos los usuarios (Empleados y Admin)
    tab_registro, tab_tabla = st.tabs(["📝 Registrar Venta", "📊 Ver Planilla"])

    # --- PESTAÑA 1: REGISTRO DE VENTAS ---
    with tab_registro:
        st.title("🛒 Registro de Ventas")
        with st.form("form_venta", clear_on_submit=True):
            producto = st.text_input("📦 Producto:")
            categoria = st.selectbox("🏷️ Categoría:", ["Bebidas", "Comida", "Limpieza", "Varios"])
            precio = st.number_input("💵 Precio ($):", min_value=0.0, step=50.0)
            pago = st.radio("💳 Método de Pago:", ["Efectivo", "Transferencia", "Débito", "Crédito"], horizontal=True)
            enviar = st.form_submit_button("✅ Registrar Venta")

        if enviar:
            if not producto or precio <= 0:
                st.warning("⚠️ Por favor completa el nombre del producto y un precio válido.")
            else:
                # Se obtiene la hora exacta de Argentina (GMT-3)
                zona_ar = ZoneInfo("America/Argentina/Buenos_Aires")
                fecha_actual = datetime.now(zona_ar).strftime("%Y-%m-%d %H:%M:%S")
                try:
                    nueva_fila = [fecha_actual, producto, categoria, precio, pago, st.session_state['name']]
                    columna_a = [val for val in sheet.col_values(1) if val.strip() != ""]
                    siguiente_fila = len(columna_a) + 1
                    sheet.update(range_name=f"A{siguiente_fila}:F{siguiente_fila}", values=[nueva_fila])
                    st.success(f"¡Venta registrada por {st.session_state['name']}!\n\n**Producto:** {producto} | **Total:** ${precio}")
                except Exception as error:
                    st.error(f"Error al guardar los datos: {error}")

    # --- PESTAÑA 2: VISUALIZACIÓN DE PLANILLA Y BOTÓN A GOOGLE SHEETS ---
    with tab_tabla:
        st.title("📊 Planilla en Tiempo Real")
        
        # AQUÍ PONES LA URL DE TU PLANILLA PARA LOS EMPLEADOS:
        st.link_button(
            label="🔗 Abrir Google Sheets en pestaña nueva",
            url="https://docs.google.com/spreadsheets/d/1s0C6CZ4x3ZuLHCn3hx0TG6N5GbDLuvE-aW44kqZ8VtU/edit?gid=0#gid=0",
            use_container_width=True
        )
        
        st.write("---")
        st.subheader("📋 Datos Registrados (Solo Lectura)")
        
        # Carga segura de los datos
        try:
            todos_los_valores = sheet.get_all_values()
            if len(todos_los_valores) > 1:
                encabezados = todos_los_valores[0]
                filas = todos_los_valores[1:]
                df = pd.DataFrame(filas, columns=encabezados)
                st.dataframe(df, use_container_width=True)
            elif len(todos_los_valores) == 1:
                st.info("La planilla solo tiene los encabezados pero no hay ventas registradas.")
            else:
                st.info("La planilla está completamente vacía.")
        except Exception as e:
            st.error(f"Error al cargar la vista previa: {e}")