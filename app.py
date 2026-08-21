import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

# Configuración de la página para celulares
st.set_page_config(page_title="Registro de Ventas", page_icon="📝", layout="centered")          

st.title("🛒 Registro de Ventas")

# 1. Conexión a Google Sheets leyendo los Secrets de Streamlit
@st.cache_resource
def conectar_sheets():
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    # Lee directamente las credenciales guardadas en Secrets
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"], 
        scopes=scopes
    )
    client = gspread.authorize(creds)
    # Abre la hoja usando el ID exacto
    sheet = client.open_by_key("1s0C6CZ4x3ZuLHCn3hx0TG6N5GbDLuvE-aW44kqZ8VtU").sheet1
    return sheet

try:
    sheet = conectar_sheets()
except Exception as error:
    st.error(f"Error al conectar con Google Sheets: {error}")

# 2. Formulario visual para los empleados
with st.form("form_venta", clear_on_submit=True):
    producto = st.text_input("📦 Producto:")
    
    categoria = st.selectbox(
        "🏷️ Categoría:",
        ["Bebidas", "Comida", "Limpieza", "Varios"]
    )
    
    precio = st.number_input("💵 Precio ($):", min_value=0.0, step=50.0)
    
    pago = st.radio(
        "💳 Método de Pago:",
        ["Efectivo", "Transferencia", "Débito", "Crédito"],
        horizontal=True
    )
    
    enviar = st.form_submit_button("✅ Registrar Venta")

# 3. Procesar y guardar los datos
if enviar:
    if not producto or precio <= 0:
        st.warning("⚠️ Por favor completa el nombre del producto y un precio válido.")
    else:
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            nueva_fila = [fecha_actual, producto, categoria, precio, pago]
            
            # Cuenta filas ocupadas solo en la Columna A para evitar saltos por la tabla lateral
            columna_a = [val for val in sheet.col_values(1) if val.strip() != ""]
            siguiente_fila = len(columna_a) + 1
            
            # Inserta exactamente en las columnas A a E
            sheet.update(range_name=f"A{siguiente_fila}:E{siguiente_fila}", values=[nueva_fila])
            
            st.success(f"¡Venta registrada!\n\n**Producto:** {producto} | **Total:** ${precio}")
        except Exception as error:
            st.error(f"Error al guardar los datos: {error}")