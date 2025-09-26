import streamlit as st
import pandas as pd
from datetime import datetime
import os

# Archivo Excel donde se guardarán las ventas
archivo_excel = "ventas_lavanderia.xlsx"

# Productos y precios
lavadoras_secadoras = {
    "Lavadora 16 kg 🧺": 140,
    "Lavadora 9 kg 🧺": 85,
    "Lavadora 4 kg 🧺": 50,
    "Secadora 9 min (15') 🔥": 30,
    "Secadora 9 min (30') 🔥": 60
}

detergentes = {
    "Jabón 🧴": 10,
    "Suavizante 🧴": 10,
    "Desmugrante 🧴": 15
}

bolsas = {
    "Bolsa chica 🛍️": 5,
    "Bolsa mediana 🛍️": 6,
    "Bolsa grande 🛍️": 7
}

st.title("Sistema de Cobro - Lavandería 🧺")

seleccion = {}

# Secciones de productos
st.header("Lavadoras y Secadoras 🔥")
for producto, precio in lavadoras_secadoras.items():
    if producto not in st.session_state:
        st.session_state[producto] = 0
    cantidad = st.number_input(f"{producto} (${precio})", min_value=0, step=1, key=producto)
    if cantidad > 0:
        seleccion[producto] = cantidad

st.header("Detergentes🧴")
for producto, precio in detergentes.items():
    if producto not in st.session_state:
        st.session_state[producto] = 0
    cantidad = st.number_input(f"{producto} (${precio})", min_value=0, step=1, key=producto)
    if cantidad > 0:
        seleccion[producto] = cantidad

st.header("Bolsas 🛍️")
for producto, precio in bolsas.items():
    if producto not in st.session_state:
        st.session_state[producto] = 0
    cantidad = st.number_input(f"{producto} (${precio})", min_value=0, step=1, key=producto)
    if cantidad > 0:
        seleccion[producto] = cantidad

# Tabla venta actual
venta_actual = []
total_venta = 0
for producto, cantidad in seleccion.items():
    precio_unitario = {**lavadoras_secadoras, **detergentes, **bolsas}[producto]
    subtotal = precio_unitario * cantidad
    venta_actual.append([producto, cantidad, precio_unitario, subtotal])
    total_venta += subtotal

if venta_actual:
    st.subheader("📝 Detalle de la venta actual")
    df_venta = pd.DataFrame(venta_actual, columns=["Producto", "Cantidad", "Precio Unitario", "Subtotal"])
    st.table(df_venta)
    st.write(f"💰 **Total de la venta actual:** ${total_venta}")

# Cobro
pago = st.number_input("💵 Ingresa el monto entregado por el cliente", min_value=0.0, step=1.0)

# Botón Cobrar y Guardar Venta
if st.button("💳 Cobrar y Guardar Venta"):
    if total_venta == 0:
        st.error("❌ No hay productos seleccionados")
    elif pago >= total_venta:
        cambio = pago - total_venta

        # Guardar los datos de la venta
        fecha = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        df_nueva_venta = pd.DataFrame(
            [[fecha, producto, cantidad, subtotal] for producto, cantidad, subtotal in zip(
                [v[0] for v in venta_actual],
                [v[1] for v in venta_actual],
                [v[3] for v in venta_actual]
            )],
            columns=["Fecha", "Producto", "Cantidad", "Total"]
        )
        if os.path.exists(archivo_excel):
            df_existente = pd.read_excel(archivo_excel)
            df_guardar = pd.concat([df_existente, df_nueva_venta], ignore_index=True)
        else:
            df_guardar = df_nueva_venta
        df_guardar.to_excel(archivo_excel, index=False)

        # Mostrar mensaje del cambio
        st.success(f"🎉 Cambio a entregar: ${cambio}")
        st.success("✅ Venta guardada en Excel con éxito")

    else:
        st.error("❌ El monto entregado es insuficiente")

# Botón para reiniciar los campos para una nueva venta
def reiniciar_campos():
    for key in lavadoras_secadoras:
        st.session_state[key] = 0
    for key in detergentes:
        st.session_state[key] = 0
    for key in bolsas:
        st.session_state[key] = 0

st.button("🆕 Nueva venta", on_click=reiniciar_campos)

# Historial de ventas
if st.checkbox("📊 Ver historial de ventas"):
    if os.path.exists(archivo_excel):
        df_historial = pd.read_excel(archivo_excel)
        st.dataframe(df_historial)
        st.write(f"💰 **Total acumulado:** ${df_historial['Total'].sum()}")
    else:
        st.write("📄 Aún no hay ventas registradas.")

# Resumen diario detallado por producto
if os.path.exists(archivo_excel):
    df_historial = pd.read_excel(archivo_excel)
    fecha_hoy = datetime.now().strftime('%Y-%m-%d')
    df_hoy = df_historial[df_historial['Fecha'].str.contains(fecha_hoy)]

    if not df_hoy.empty:
        st.subheader(f"📋 Resumen detallado de productos usados hoy ({fecha_hoy})")

        # Lavadoras y secadoras
        st.write("🧺 **Lavadoras y Secadoras:**")
        for producto in lavadoras_secadoras:
            total = df_hoy[df_hoy['Producto'] == producto]['Cantidad'].sum()
            st.write(f"- {producto}: {total}")

        # Detergentes
        st.write("🧴 **Detergentes y Químicos:**")
        for producto in detergentes:
            total = df_hoy[df_hoy['Producto'] == producto]['Cantidad'].sum()
            st.write(f"- {producto}: {total}")

        # Bolsas
        st.write("🛍️ **Bolsas:**")
        for producto in bolsas:
            total = df_hoy[df_hoy['Producto'] == producto]['Cantidad'].sum()
            st.write(f"- {producto}: {total}")

    else:
        st.write("📄 No hay ventas registradas hoy.")

# Botón para reiniciar todo el archivo Excel
if st.button("🗑️ Reiniciar todas las ventas"):
    if os.path.exists(archivo_excel):
        os.remove(archivo_excel)
    st.warning("⚠️ Archivo Excel eliminado. Todas las ventas han sido borradas.")