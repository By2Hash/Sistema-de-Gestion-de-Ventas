from fastapi import FastAPI, Form
from registrar_ventas import agregar_venta

app = FastAPI()


@app.post("/webhook")
async def recibir_whatsapp(Body: str = Form(...)):
    # Limpiamos el texto que llega por WhatsApp
    mensaje = Body.strip()
    print(f"📩 Mensaje recibido por WhatsApp: {mensaje}")

    # Ejemplo sencillo de mensaje: "Coca Cola 1.5L, Bebida, 2500, Efectivo"
    partes = [p.strip() for p in mensaje.split(",")]

    if len(partes) >= 4:
        producto, categoria, precio, forma_pago = partes[:4]
        try:
            # Llama a la función que ya construimos para registrar en Sheets
            agregar_venta(
                producto=producto,
                categoria=categoria,
                precio=int(precio),
                forma_pago=forma_pago,
            )
            return (
                "<?xml version=\"1.0\" encoding=\"UTF-8\"?><Response><Message>"
                f"✅ Venta registrada: {producto} (${precio})"
                "</Message></Response>"
            )
        except Exception as e:
            print(f"Error al procesar: {e}")

    return (
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?><Response><Message>"
        "⚠️ Formato incorrecto. Envía: Producto, Categoría, Precio, Pago"
        "</Message></Response>"
    )