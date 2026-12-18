# Desarrollado con ayuda de Claude (Anthropic). Uso de IA declarado según las reglas del proyecto final de CS50.
"""Registro e inicio de sesión. Las contraseñas nunca se guardan en texto plano."""
import hashlib
import hmac
import os
import sqlite3

from src.database import conectar


def _cifrar(clave, sal):
    return hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, 200_000)


def registrar(nombre, clave, ruta=None):
    nombre = nombre.strip().lower()
    if len(nombre) < 3:
        raise ValueError("El usuario debe tener al menos 3 caracteres.")
    if len(clave) < 6:
        raise ValueError("La contraseña debe tener al menos 6 caracteres.")
    sal = os.urandom(16)
    try:
        with conectar(ruta) as conexion:
            conexion.execute(
                "INSERT INTO usuarios (nombre, sal, clave) VALUES (?, ?, ?)",
                (nombre, sal, _cifrar(clave, sal)),
            )
    except sqlite3.IntegrityError:
        raise ValueError("Ese usuario ya existe.")


def iniciar_sesion(nombre, clave, ruta=None):
    """Devuelve el id del usuario, o None si los datos son incorrectos."""
    with conectar(ruta) as conexion:
        fila = conexion.execute(
            "SELECT id, sal, clave FROM usuarios WHERE nombre = ?",
            (nombre.strip().lower(),),
        ).fetchone()
    if fila and hmac.compare_digest(fila[2], _cifrar(clave, fila[1])):
        return fila[0]
    return None
