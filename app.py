# Desarrollado con ayuda de Claude (Anthropic). Uso de IA declarado según las reglas del proyecto final de CS50.
"""Control de gastos personales. Ejecutar con: streamlit run app.py"""
from datetime import date

import streamlit as st

from src import analisis, auth, reportes, transacciones as tx
from src.estructuras import Pila
from src.database import crear_tablas

st.set_page_config(page_title="Control de gastos", page_icon="💰", layout="wide")
crear_tablas()

ICONOS = {
    "Sueldo": "💼", "Mesada": "🎁", "Ventas": "🛍️", "Otros ingresos": "💵",
    "Comida": "🍽️", "Transporte": "🚌", "Estudios": "📚", "Servicios": "💡",
    "Salud": "🩺", "Ocio": "🎬", "Otros gastos": "📦",
}

ESTILOS = """
<style>
.block-container {padding-top: 2.5rem; max-width: 1100px;}
[data-testid="stForm"] {background: #ffffff; border: 1px solid #e2e8f0;
    border-radius: 16px; box-shadow: 0 4px 14px rgba(15, 23, 42, .06);}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {
    border-radius: 10px; transition: transform .15s, box-shadow .15s;}
.stButton button:hover, .stDownloadButton button:hover,
.stFormSubmitButton button:hover {
    transform: translateY(-1px); box-shadow: 0 4px 12px rgba(79, 70, 229, .25);}
.banner {background: linear-gradient(120deg, #4f46e5, #0d9488); color: #fff;
    border-radius: 18px; padding: 22px 28px; margin-bottom: 18px;}
.banner h1 {color: #fff; font-size: 1.8rem; margin: 0; padding: 0;}
.banner p {margin: 4px 0 0; opacity: .9;}
.tarjetas {display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 18px;}
.tarjeta {flex: 1 1 200px; border-radius: 16px; padding: 16px 20px;
    border-left: 6px solid; color: #0f172a;}
.tarjeta span {font-size: .9rem; color: #475569;}
.tarjeta strong {display: block; font-size: 1.7rem;}
.barra {background: #e2e8f0; border-radius: 99px; height: 10px;
    overflow: hidden; margin: 6px 0 4px;}
.barra div {height: 100%; border-radius: 99px;}
</style>
"""
st.markdown(ESTILOS, unsafe_allow_html=True)


def con_icono(categoria):
    return f"{ICONOS.get(categoria, '')} {categoria}"


def banner(titulo, texto):
    st.markdown(f'<div class="banner"><h1>{titulo}</h1><p>{texto}</p></div>',
                unsafe_allow_html=True)


def tarjetas(ingresos, gastos, saldo):
    datos = [
        ("📈 Ingresos del mes", ingresos, "#16a34a", "#dcfce7"),
        ("📉 Gastos del mes", gastos, "#e11d48", "#ffe4e6"),
        ("👛 Saldo del mes", saldo, "#4f46e5", "#e0e7ff"),
    ]
    html = "".join(
        f'<div class="tarjeta" style="border-color:{borde};background:{fondo}">'
        f'<span>{titulo}</span><strong>Bs {valor:,.2f}</strong></div>'
        for titulo, valor, borde, fondo in datos
    )
    st.markdown(f'<div class="tarjetas">{html}</div>', unsafe_allow_html=True)


def pantalla_acceso():
    centro = st.columns([1, 2, 1])[1]
    with centro:
        banner("💰 Control de gastos", "Ordena tu dinero de forma sencilla.")
        entrar, crear = st.tabs(["🔑 Iniciar sesión", "✨ Crear cuenta"])

    with entrar:
        with st.form("login"):
            nombre = st.text_input("Usuario")
            clave = st.text_input("Contraseña", type="password")
            if st.form_submit_button("Entrar", type="primary"):
                usuario_id = auth.iniciar_sesion(nombre, clave)
                if usuario_id is None:
                    st.error("Usuario o contraseña incorrectos.")
                else:
                    st.session_state.usuario_id = usuario_id
                    st.session_state.nombre = nombre.strip().lower()
                    st.rerun()

    with crear:
        with st.form("registro", clear_on_submit=True):
            nombre = st.text_input("Nuevo usuario")
            clave = st.text_input("Nueva contraseña", type="password")
            if st.form_submit_button("Registrarme"):
                try:
                    auth.registrar(nombre, clave)
                    st.success("Cuenta creada. Ya puedes iniciar sesión.")
                except ValueError as error:
                    st.error(str(error))


def seccion_nuevo(usuario_id):
    tipo = st.radio("Tipo", ["Gasto", "Ingreso"], horizontal=True)
    version = st.session_state.get("version_form", 0)  # cambiar la clave limpia el formulario
    with st.form(f"nuevo_{version}", clear_on_submit=True):
        fecha = st.date_input("Fecha", date.today())
        categoria = st.selectbox("Categoría", tx.CATEGORIAS[tipo],
                                 format_func=con_icono)
        monto = st.number_input("Monto (Bs)", min_value=0.0, step=1.0, format="%.2f")
        descripcion = st.text_input("Descripción (opcional)")
        guardar = st.form_submit_button("Guardar", type="primary")
    if st.button("🧹 Limpiar formulario"):
        st.session_state.version_form = version + 1
        st.rerun()
    if guardar:
        try:
            tx.agregar(usuario_id, fecha, tipo, categoria, monto, descripcion)
            st.session_state.aviso = "Movimiento guardado."
            st.rerun()
        except ValueError as error:
            st.error(str(error))


def seccion_historial(usuario_id, tabla):
    # Pila de eliminados: el último borrado es el primero en poder deshacerse.
    papelera = st.session_state.setdefault("papelera", Pila())
    if len(papelera) > 0 and st.button(f"↩️ Deshacer última eliminación ({len(papelera)})"):
        eliminado = papelera.desapilar()
        tx.agregar(usuario_id, date.fromisoformat(eliminado["fecha"]), eliminado["tipo"],
                   eliminado["categoria"], eliminado["monto"], eliminado["descripcion"])
        st.session_state.aviso = "Movimiento restaurado."
        st.rerun()

    if tabla.empty:
        st.info("Todavía no registraste movimientos.")
        return
    st.dataframe(tabla.drop(columns="id"), hide_index=True)
    st.download_button("⬇️ Exportar a Excel", reportes.exportar_excel(tabla),
                       file_name="mis_movimientos.xlsx")
    st.download_button("📄 Exportar a TXT",
                       reportes.exportar_txt(tabla, st.session_state.nombre),
                       file_name="reporte_gastos.txt", mime="text/plain")

    st.subheader("Editar o eliminar")
    filas = {fila.id: fila for fila in tabla.itertuples()}
    elegido = st.selectbox(
        "Movimiento", list(filas),
        format_func=lambda i: f"{filas[i].fecha} | {filas[i].categoria} | "
                              f"Bs {filas[i].monto:.2f} (#{i})",
    )
    actual = filas[elegido]
    tipos = ["Gasto", "Ingreso"]
    tipo = st.radio("Tipo", tipos, index=tipos.index(actual.tipo),
                    horizontal=True, key=f"tipo_{elegido}")
    categorias = tx.CATEGORIAS[tipo]
    posicion = categorias.index(actual.categoria) if actual.categoria in categorias else 0

    with st.form(f"editar_{elegido}"):
        fecha = st.date_input("Fecha", date.fromisoformat(actual.fecha))
        categoria = st.selectbox("Categoría", categorias, index=posicion,
                                 format_func=con_icono)
        monto = st.number_input("Monto (Bs)", min_value=0.0,
                                value=float(actual.monto), format="%.2f")
        descripcion = st.text_input("Descripción", actual.descripcion)
        confirmar = st.checkbox("Confirmo que quiero eliminarlo")
        guardar = st.form_submit_button("Guardar cambios")
        borrar = st.form_submit_button("Eliminar")

    if guardar:
        try:
            tx.editar(usuario_id, elegido, fecha, tipo, categoria, monto, descripcion)
            st.session_state.aviso = "Cambios guardados."
            st.rerun()
        except ValueError as error:
            st.error(str(error))
    if borrar:
        if confirmar:
            papelera.apilar({"fecha": actual.fecha, "tipo": actual.tipo,
                             "categoria": actual.categoria, "monto": actual.monto,
                             "descripcion": actual.descripcion})
            tx.eliminar(usuario_id, elegido)
            st.session_state.aviso = "Movimiento eliminado."
            st.rerun()
        else:
            st.warning("Marca la casilla de confirmación para eliminar.")


def seccion_presupuestos(usuario_id, tabla_mes):
    with st.form("presupuesto"):
        categoria = st.selectbox("Categoría de gasto", tx.CATEGORIAS["Gasto"],
                                 format_func=con_icono)
        monto = st.number_input("Límite mensual (Bs)", min_value=0.0, step=10.0)
        if st.form_submit_button("Guardar presupuesto"):
            try:
                tx.guardar_presupuesto(usuario_id, categoria, monto)
                st.session_state.aviso = "Presupuesto guardado."
                st.rerun()
            except ValueError as error:
                st.error(str(error))

    estados = reportes.estado_presupuestos(
        tabla_mes, tx.obtener_presupuestos(usuario_id))
    for e in estados:
        color = {"ok": "#16a34a", "cerca": "#f59e0b", "excedido": "#e11d48"}[e["alerta"]]
        avance = min(e["gastado"] / e["limite"], 1.0) * 100
        st.markdown(
            f"**{con_icono(e['categoria'])}**: Bs {e['gastado']:,.2f} "
            f"de Bs {e['limite']:,.2f}"
            f'<div class="barra"><div style="width:{avance:.0f}%;'
            f'background:{color}"></div></div>',
            unsafe_allow_html=True,
        )
        if e["alerta"] == "excedido":
            st.error(f"Superaste el presupuesto de {e['categoria']}.", icon="🚨")
        elif e["alerta"] == "cerca":
            st.warning(f"Estás cerca del límite en {e['categoria']}.", icon="⚠️")


def seccion_graficos(tabla, tabla_mes):
    if tabla.empty:
        st.info("Registra movimientos para ver los gráficos.")
        return
    st.subheader("Gastos del mes por categoría")
    por_categoria = reportes.gastos_por_categoria(tabla_mes)
    if por_categoria.empty:
        st.info("No hay gastos en el mes seleccionado.")
    else:
        st.bar_chart(por_categoria.reset_index(), x="categoria", y="monto",
                     color="categoria", horizontal=True)
    st.subheader("Evolución mensual")
    st.bar_chart(reportes.evolucion_mensual(tabla),
                 color=["#16a34a", "#e11d48"], stack=False)


def seccion_analisis(tabla, mes):
    """Analiza los movimientos con algoritmos y estructuras escritos a mano (src/)."""
    st.write("Este análisis usa código propio: una **tabla hash** suma los gastos por "
             "categoría, **merge sort** ordena los movimientos y la **búsqueda binaria** "
             "encuentra un monto exacto.")
    if tabla.empty:
        st.info("Registra movimientos para analizarlos.")
        return
    st.download_button("⬇️ Descargar CSV", reportes.exportar_csv(tabla),
                       file_name="movimientos.csv", mime="text/csv")

    solo_mes = st.checkbox(f"Analizar solo {mes}", value=True)
    orden = st.radio("Ordenar por", analisis.ORDENES, horizontal=True)
    buscar = st.checkbox("Buscar un monto exacto (búsqueda binaria)")
    monto = st.number_input("Monto a buscar (Bs)", min_value=0.01, value=10.0,
                            step=1.0, format="%.2f") if buscar else None
    if st.button("Ejecutar análisis", type="primary"):
        try:
            texto = analisis.generar_reporte(
                analisis.desde_tabla(tabla), "tus movimientos",
                mes if solo_mes else None, orden,
                round(monto * 100) if monto else None)
            st.code(texto, language="text")
        except ValueError as error:
            st.error(str(error))


def panel(usuario_id):
    st.sidebar.subheader("👤 Mi cuenta")
    st.sidebar.write(f"Hola, **{st.session_state.nombre}**")
    tabla = tx.listar(usuario_id)
    meses = sorted(set(tabla["fecha"].str[:7]) | {date.today().strftime("%Y-%m")},
                   reverse=True)
    actual = date.today().strftime("%Y-%m")
    mes = st.sidebar.selectbox("Mes", meses, index=meses.index(actual))
    if st.sidebar.button("Cerrar sesión"):
        st.session_state.clear()
        st.rerun()
    with st.sidebar.expander("⚠️ Reiniciar mis datos"):
        st.caption("Borra todos tus movimientos y presupuestos. Tu cuenta se mantiene. "
                   "No se puede deshacer.")
        seguro = st.checkbox("Sí, quiero borrar todo")
        if st.button("Reiniciar datos", disabled=not seguro):
            tx.reiniciar_datos(usuario_id)
            for clave in ("papelera", "version_form"):
                st.session_state.pop(clave, None)
            st.session_state.aviso = "Datos reiniciados."
            st.rerun()

    banner("💰 Mis finanzas", f"Resumen del periodo {mes}")
    if "aviso" in st.session_state:
        st.toast(st.session_state.pop("aviso"), icon="✅")

    tabla_mes = reportes.filtrar_mes(tabla, mes)
    ingresos, gastos, saldo = tx.totales_mes(usuario_id, mes)  # SQL: SUM + GROUP BY
    tarjetas(ingresos, gastos, saldo)

    t1, t2, t3, t4, t5 = st.tabs(
        ["➕ Nuevo", "📋 Historial", "🎯 Presupuestos", "📊 Gráficos", "🧮 Análisis"])
    with t1:
        seccion_nuevo(usuario_id)
    with t2:
        seccion_historial(usuario_id, tabla)
    with t3:
        seccion_presupuestos(usuario_id, tabla_mes)
    with t4:
        seccion_graficos(tabla, tabla_mes)
    with t5:
        seccion_analisis(tabla, mes)


if "usuario_id" in st.session_state:
    panel(st.session_state.usuario_id)
else:
    pantalla_acceso()
