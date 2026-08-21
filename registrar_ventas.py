from datetime import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# 1. Configurar credenciales
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]
creds = ServiceAccountCredentials.from_json_keyfile_name(
    "credenciales.json", scope
)
client = gspread.authorize(creds)

# 2. Abrir el libro y seleccionar las dos pestañas
libro = client.open("Sistema Kiosco")
hoja_ventas = libro.worksheet("1. Registro de Ventas")
hoja_inventario = libro.worksheet("2. Inventario y Stock")


def descontar_stock(producto_nombre, cantidad=1):
    """Busca un producto en la hoja de inventario y resta la cantidad vendida."""
    try:
        # Busca en la Columna A (Producto) la celda que coincide con el nombre
        celda = hoja_inventario.find(producto_nombre)

        if celda:
            fila = celda.row
            # Obtiene el stock actual desde la Columna C (columna 3)
            stock_actual = int(hoja_inventario.cell(fila, 3).value or 0)
            nuevo_stock = max(0, stock_actual - cantidad)

            # Actualiza el valor en la Columna C de esa fila
            hoja_inventario.update_cell(fila, 3, nuevo_stock)
            print(
                f"📦 Stock de '{producto_nombre}' actualizado: {stock_actual} ➔ {nuevo_stock}"
            )
            return True
    except gspread.exceptions.CellNotFound:
        # Si el producto no está registrado en el inventario (ej. venta suelta por categoría)
        print(
            f"ℹ️ El producto '{producto_nombre}' no está en la hoja de Inventario. Se registró solo la venta."
        )
        return False


def agregar_venta(
    producto, categoria, precio, forma_pago, notas="", cantidad=1
):
    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    nueva_fila = [fecha_hora, producto, categoria, precio, forma_pago, notas]

    # Trae los valores de la Columna A y elimina las celdas vacías del final
    columna_a = [
        val for val in hoja_ventas.col_values(1) if val.strip() != ""
    ]
    siguiente_fila = len(columna_a) + 1

    # Inserta exactamente en la siguiente fila disponible
    hoja_ventas.update(
        range_name=f"A{siguiente_fila}:F{siguiente_fila}", values=[nueva_fila]
    )
    print(f"✅ Venta registrada en la fila {siguiente_fila} de 'Ventas'.")

    # Intenta descontar el stock
    descontar_stock(producto, cantidad)


# --- PRUEBA ---
if __name__ == "__main__":
    # Probamos vendiendo 1 unidad de 'Coca Cola 1.5L'
    agregar_venta(
        producto="Coca Cola 1.5L",
        categoria="Bebida",
        precio=2500,
        forma_pago="Efectivo",
        notas="Prueba con stock",
        cantidad=1,
    )