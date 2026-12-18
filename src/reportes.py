# Desarrollado con ayuda de Claude (Anthropic). Uso de IA declarado según las reglas del proyecto final de CS50.
"""Cálculos, alertas y exportación a Excel."""
from io import BytesIO

import pandas as pd


def filtrar_mes(tabla, mes):
    """mes tiene el formato 'AAAA-MM'."""
    return tabla[tabla["fecha"].str.startswith(mes)]


def resumen(tabla):
    ingresos = tabla.loc[tabla["tipo"] == "Ingreso", "monto"].sum()
    gastos = tabla.loc[tabla["tipo"] == "Gasto", "monto"].sum()
    return round(ingresos, 2), round(gastos, 2), round(ingresos - gastos, 2)


def gastos_por_categoria(tabla):
    gastos = tabla[tabla["tipo"] == "Gasto"]
    return gastos.groupby("categoria")["monto"].sum().sort_values(ascending=False)


def evolucion_mensual(tabla):
    datos = tabla.assign(mes=tabla["fecha"].str[:7])
    pivote = datos.pivot_table(
        index="mes", columns="tipo", values="monto",
        aggfunc="sum", fill_value=0,
    )
    return pivote.reindex(columns=["Ingreso", "Gasto"], fill_value=0)


def estado_presupuestos(tabla_mes, presupuestos):
    """Alerta 'ok' (<80 %), 'cerca' (80 % a 100 %) o 'excedido' (>100 %)."""
    gastado = gastos_por_categoria(tabla_mes)
    estados = []
    for categoria, limite in presupuestos.items():
        total = round(float(gastado.get(categoria, 0)), 2)
        if total > limite:
            alerta = "excedido"
        elif total >= 0.8 * limite:
            alerta = "cerca"
        else:
            alerta = "ok"
        estados.append({"categoria": categoria, "gastado": total,
                        "limite": limite, "alerta": alerta})
    return estados


def exportar_excel(tabla):
    salida = BytesIO()
    with pd.ExcelWriter(salida, engine="openpyxl") as escritor:
        tabla.drop(columns="id").to_excel(escritor, index=False,
                                          sheet_name="Movimientos")
        hoja = escritor.sheets["Movimientos"]
        # Una descripción que empiece con "=" debe quedar como texto, no fórmula.
        for fila in hoja.iter_rows(min_row=2):
            for celda in fila:
                if celda.data_type == "f":
                    celda.data_type = "s"
        for letra, ancho in zip("ABCDE", (12, 10, 18, 12, 40)):
            hoja.column_dimensions[letra].width = ancho
    return salida.getvalue()


def exportar_txt(tabla, usuario):
    """Reporte de texto plano con resumen, gastos por categoría y movimientos."""
    from datetime import datetime

    ingresos, gastos, saldo = resumen(tabla)
    lineas = [
        "=" * 60,
        "REPORTE DE CONTROL DE GASTOS",
        "=" * 60,
        f"Usuario : {usuario}",
        f"Generado: {datetime.now():%Y-%m-%d %H:%M}",
        "",
        "RESUMEN GENERAL",
        "-" * 60,
        f"Ingresos totales: Bs {ingresos:>12,.2f}",
        f"Gastos totales  : Bs {gastos:>12,.2f}",
        f"Saldo           : Bs {saldo:>12,.2f}",
        "",
        "GASTOS POR CATEGORIA",
        "-" * 60,
    ]
    por_categoria = gastos_por_categoria(tabla)
    if por_categoria.empty:
        lineas.append("(sin gastos)")
    for categoria, monto in por_categoria.items():
        lineas.append(f"{categoria:<20} Bs {monto:>12,.2f}")
    lineas += ["", "MOVIMIENTOS", "-" * 60]
    if tabla.empty:
        lineas.append("(sin movimientos)")
    for fila in tabla.itertuples():
        signo = "+" if fila.tipo == "Ingreso" else "-"
        lineas.append(
            f"{fila.fecha}  {fila.categoria:<16} {signo}Bs {fila.monto:>10,.2f}"
            f"  {fila.descripcion}".rstrip()
        )
    return "\n".join(lineas).encode("utf-8")


def _limpiar_descripcion(texto):
    """Deja la descripción lista para el CSV: sin comas ni saltos de línea (el CSV
    se separa por comas) y sin fórmulas de Excel."""
    texto = " ".join(texto.replace(",", ";").split())
    if texto[:1] in ("=", "+", "-", "@"):
        texto = "'" + texto
    return texto


def exportar_csv(tabla):
    """CSV 'fecha,tipo,categoria,monto,descripcion' que lee analizar.py."""
    lineas = ["fecha,tipo,categoria,monto,descripcion"]
    for fila in tabla.itertuples():
        lineas.append(
            f"{fila.fecha},{fila.tipo},{fila.categoria},{fila.monto:.2f},"
            f"{_limpiar_descripcion(fila.descripcion)}"
        )
    return ("\n".join(lineas) + "\n").encode("utf-8")
