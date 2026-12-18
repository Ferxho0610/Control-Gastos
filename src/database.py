# Desarrollado con ayuda de Claude (Anthropic). Uso de IA declarado según las reglas del proyecto final de CS50.
"""Conexión y creación de la base de datos SQLite."""
import sqlite3
from contextlib import contextmanager

RUTA_BD = "gastos.db"

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    sal BLOB NOT NULL,
    clave BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    fecha TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('Ingreso', 'Gasto')),
    categoria TEXT NOT NULL,
    centavos INTEGER NOT NULL CHECK (centavos > 0),
    descripcion TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS presupuestos (
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    categoria TEXT NOT NULL,
    centavos INTEGER NOT NULL CHECK (centavos > 0),
    PRIMARY KEY (usuario_id, categoria)
);
-- Indice: acelera las consultas por usuario y rango de fechas (sin él SQLite
-- tendría que revisar todos los movimientos de todos los usuarios).
CREATE INDEX IF NOT EXISTS idx_movimientos_usuario_fecha
    ON movimientos (usuario_id, fecha);
"""


@contextmanager
def conectar(ruta=None):
    """Abre la base de datos, guarda los cambios y la cierra."""
    conexion = sqlite3.connect(ruta or RUTA_BD)
    conexion.execute("PRAGMA foreign_keys = ON")
    try:
        with conexion:
            yield conexion
    finally:
        conexion.close()


def crear_tablas(ruta=None):
    with conectar(ruta) as conexion:
        conexion.executescript(ESQUEMA)
