# 🛒 KioscoApp - Sistema Móvil de Registro de Ventas

Aplicación web interactiva desarrollada para la gestión y registro de ventas en tiempo real para kioscos y comercios minoristas, optimizada para dispositivos móviles (PWA/Mobile-First).

---

## 🚀 Características Principales

- **Control de Acceso y Autenticación:** Sistema de inicio de sesión con roles diferenciados (**Administrador** y **Empleado**).
- **Registro de Ventas en Tiempo Real:** Formulario intuitivo con actualización directa a base de datos externa sin sobrescribir información.
- **Persistencia de Datos Protegida:** Integración mediante API con Google Sheets en modo restringido.
- **Mecanismo de Recuperación:** Sistema de restablecimiento de contraseña mediante PIN maestro.
- **Despliegue Continuo (CI/CD):** Integrado con Streamlit Cloud y flujo de trabajo mediante Git/GitHub.

---

## 🛠️ Tecnologías Utilizadas

- **Lenguaje:** Python 3.10+
- **Frontend / Framework:** Streamlit
- **Autenticación:** `streamlit-authenticator`
- **Base de Datos / Backend:** Google Sheets API (`gspread`, `google-auth`)
- **Control de Versiones & CI/CD:** Git, GitHub, Streamlit Community Cloud

---

## 🔒 Seguridad y Buenas Prácticas

- **Protección de Credenciales:** Manejo de claves privadas e información sensible mediante variables de entorno en formato TOML (`st.secrets`).
- **Exclusión de Archivos Sensibles:** Configuración de `.gitignore` para prevenir la exposición de llaves de Google Service Account en repositorios públicos.

---

## 💻 Instalación y Configuración Local

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/By2Hash/KioscoApp.git](https://github.com/By2Hash/KioscoApp.git)
   cd KioscoApp

## Dependencias:
  pip install -r requirements.txt

## Ejecutar la aplicación:
  streamlit run app.py
