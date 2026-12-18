# Desarrollado con ayuda de Claude (Anthropic). Uso de IA declarado según las reglas del proyecto final de CS50.
"""Operaciones sobre movimientos y presupuestos."""
import re

import pandas as pd

from src.database import conectar

CATEGORIAS = {
    "Ingreso": ["Sueldo", "Mesada", "Ventas", "Otros ingresos"],
    "Gasto": ["Comida", "Transporte", "Estudios", "Servicios",
              "Salud", "Ocio", "Otros gastos"],
}


def _a_centavos(monto):
    """Guardamos enteros para evitar errores de redondeo con decimales."""
    centavos = round(monto * 100)
    if centavos <= 0:
        raise ValueError("El monto debe ser mayor a cero.")
    return centavos


def _validar(tipo, categoria):
    if categoria not in CATEGORIAS.get(tipo, []):
        raise ValueError("La categoría no corresponde al tipo de movimiento.")


def agregar(usuario_id, fecha, tipo, categoria, monto, descripcion="", ruta=None):
    _validar(tipo, categoria)
    with conectar(ruta) as conexion:
        conexion.execute(
            "INSERT INTO movimientos "
            "(usuario_id, fecha, tipo, categoria, centavos, descripcion) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (usuario_id, fecha.isoformat(), tipo, categoria,
             _a_centavos(monto), descripcion.strip()),
        )


def editar(usuario_id, movimiento_id, fecha, tipo, categoria, monto,
           descripcion="", ruta=None):
    _validar(tipo, categoria)
    with conectar(ruta) as conexion:
        conexion.execute(
            "UPDATE movimientos SET fecha = ?, tipo = ?, categoria = ?, "
            "centavos = ?, descripcion = ? WHERE id = ? AND usuario_id = ?",
            (fecha.isoformat(), tipo, categoria, _a_centavos(monto),
             descripcion.strip(), movimiento_id, usuario_id),
        )


def eliminar(usuario_id, movimiento_id, ruta=None):
    with conectar(ruta) as conexion:
        conexion.execute(
            "DELETE FROM movimientos WHERE id = ? AND usuario_id = ?",
            (movimiento_id, usuario_id),
        )


def reiniciar_datos(usuario_id, ruta=None):
    """Borra todos los movimientos y presupuestos de ese usuario (no su cuenta)."""
    with conectar(ruta) as conexion:  # una sola transacción: todo o nada
        conexion.execute("DELETE FROM movimientos WHERE usuario_id = ?", (usuario_id,))
        conexion.execute("DELETE FROM presupuestos WHERE usuario_id = ?", (usuario_id,))


def listar(usuario_id, ruta=None):
    with conectar(ruta) as conexion:
        filas = conexion.execute(
            "SELECT id, fecha, tipo, categoria, centavos, descripcion "
            "FROM movimientos WHERE usuario_id = ? ORDER BY fecha DESC, id DESC",
            (usuario_id,),
        ).fetchall()
    tabla = pd.DataFrame(
        filas,
        columns=["id", "fecha", "tipo", "categoria", "monto", "descripcion"],
    )
    tabla["monto"] = tabla["monto"].astype(float) / 100
    return tabla


def guardar_presupuesto(usuario_id, categoria, monto, ruta=None):
    _validar("Gasto", categoria)
    with conectar(ruta) as conexion:
        conexion.execute(
            "INSERT INTO presupuestos (usuario_id, categoria, centavos) "
            "VALUES (?, ?, ?) ON CONFLICT (usuario_id, categoria) "
            "DO UPDATE SET centavos = excluded.centavos",
            (usuario_id, categoria, _a_centavos(monto)),
        )


def obtener_presupuestos(usuario_id, ruta=None):
    with conectar(ruta) as conexion:
        filas = conexion.execute(
            "SELECT categoria, centavos FROM presupuestos WHERE usuario_id = ?",
            (usuario_id,),
        ).fetchall()
    return {categoria: centavos / 100 for categoria, centavos in filas}


def _rango_del_mes(mes):
    """'2026-12' -> ('2026-12-01', '2026-12-31'). Las fechas ISO se ordenan como texto."""
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", mes):
        raise ValueError("El mes debe tener el formato AAAA-MM.")
    return f"{mes}-01", f"{mes}-31"


def totales_mes(usuario_id, mes, ruta=None):
    """Ingresos, gastos y saldo de un mes, calculados por SQL (SUM + GROUP BY).

    La condición por rango de fechas permite usar el índice
    idx_movimientos_usuario_fecha.
    """
    desde, hasta = _rango_del_mes(mes)
    with conectar(ruta) as conexion:
        filas = conexion.execute(
            "SELECT tipo, SUM(centavos) FROM movimientos "
            "WHERE usuario_id = ? AND fecha BETWEEN ? AND ? GROUP BY tipo",
            (usuario_id, desde, hasta),
        ).fetchall()
    sumas = {tipo: centavos for tipo, centavos in filas}
    ingresos = sumas.get("Ingreso", 0)
    gastos = sumas.get("Gasto", 0)
    return ingresos / 100, gastos / 100, (ingresos - gastos) / 100


def gastos_por_categoria_sql(usuario_id, mes, ruta=None):
    """Gastos del mes por categoría, de mayor a menor, como {categoria: Bs}."""
    desde, hasta = _rango_del_mes(mes)
    with conectar(ruta) as conexion:
        filas = conexion.execute(
            "SELECT categoria, SUM(centavos) AS total FROM movimientos "
            "WHERE usuario_id = ? AND tipo = 'Gasto' AND fecha BETWEEN ? AND ? "
            "GROUP BY categoria ORDER BY total DESC",
            (usuario_id, desde, hasta),
        ).fetchall()
    return {categoria: centavos / 100 for categoria, centavos in filas}
