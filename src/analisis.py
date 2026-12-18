# Desarrollado con ayuda de Claude (Anthropic). Uso de IA declarado según las reglas del proyecto final de CS50.
"""Análisis de movimientos con algoritmos y estructuras de datos propios.

Une varias semanas del curso: archivos y hash (S2 y S4), búsqueda y
ordenamiento (S3) y estructuras de datos (S5).
"""
import hashlib
import random
import re
import time

from src.algoritmos import busqueda_binaria, merge_sort, ordenar_seleccion
from src.estructuras import TablaHash

ORDENES = ("monto", "fecha")
_MES = re.compile(r"\d{4}-(0[1-9]|1[0-2])")
_FECHA = re.compile(r"\d{4}-\d{2}-\d{2}")


def parsear_centavos(texto):
    """Convierte '85.50' en 8550 sin usar float, para no perder exactitud.

    Con decimales de computador, 0.1 + 0.2 da 0.30000000000000004. Por eso el
    dinero se maneja siempre como un entero de centavos. Lanza ValueError si el
    texto no es un monto válido (máximo dos decimales).
    """
    if not re.fullmatch(r"\d+(\.\d{1,2})?", texto.strip()):
        raise ValueError(f"Monto inválido: {texto!r}")
    enteros, _, decimales = texto.strip().partition(".")
    return int(enteros) * 100 + int(decimales.ljust(2, "0") or 0)


def leer_csv(ruta):
    """Lee un CSV 'fecha,tipo,categoria,monto,descripcion' (semana 4: archivos).

    Devuelve (movimientos, ignoradas): la lista de movimientos válidos y los
    números de las líneas que se descartaron por tener un formato inválido.
    """
    movimientos = []
    ignoradas = []
    with open(ruta, encoding="utf-8") as archivo:
        for numero, linea in enumerate(archivo, start=1):
            if numero == 1 or not linea.strip():  # encabezado y líneas vacías
                continue
            # La descripción es el último campo, así que puede llevar comas.
            partes = linea.rstrip("\r\n").split(",", 4)
            try:
                if len(partes) != 5 or not _FECHA.fullmatch(partes[0]):
                    raise ValueError("estructura")
                if partes[1] not in ("Ingreso", "Gasto") or not partes[2]:
                    raise ValueError("tipo o categoría")
                movimientos.append({
                    "fecha": partes[0], "tipo": partes[1], "categoria": partes[2],
                    "centavos": parsear_centavos(partes[3]), "descripcion": partes[4],
                })
            except ValueError:
                ignoradas.append(numero)
    return movimientos, ignoradas


def desde_tabla(tabla):
    """Convierte el DataFrame de la app en la misma lista de diccionarios del CSV."""
    return [
        {"fecha": f.fecha, "tipo": f.tipo, "categoria": f.categoria,
         "centavos": round(f.monto * 100), "descripcion": f.descripcion}
        for f in tabla.itertuples()
    ]


def dinero(centavos):
    signo = "-" if centavos < 0 else ""
    return f"{signo}{abs(centavos) // 100}.{abs(centavos) % 100:02d}"


def generar_reporte(movimientos, nombre="movimientos", mes=None, orden="monto",
                    buscar_centavos=None):
    """Arma el texto del análisis. Lanza ValueError si un argumento es inválido."""
    if mes is not None and not _MES.fullmatch(mes):
        raise ValueError("El mes debe tener el formato AAAA-MM.")
    if orden not in ORDENES:
        raise ValueError("El orden debe ser 'monto' o 'fecha'.")
    if buscar_centavos is not None and buscar_centavos <= 0:
        raise ValueError("El monto a buscar debe ser mayor a cero.")

    elegidos = [m for m in movimientos if mes is None or m["fecha"].startswith(mes)]

    ingresos = gastos = 0
    por_categoria = TablaHash()  # estructura de la semana 5
    for m in elegidos:
        if m["tipo"] == "Ingreso":
            ingresos += m["centavos"]
        else:
            gastos += m["centavos"]
            por_categoria.sumar(m["categoria"], m["centavos"])

    titulo = f"=== Análisis de {nombre}" + (f" | mes {mes}" if mes else "") + " ==="
    lineas = [
        titulo,
        f"Movimientos analizados: {len(elegidos)}",
        f"Ingresos: Bs {dinero(ingresos)}",
        f"Gastos:   Bs {dinero(gastos)}",
        f"Saldo:    Bs {dinero(ingresos - gastos)}",
        "",
        "Gastos por categoría:",
    ]
    # Pocas categorías: el ordenamiento por selección (O(n²)) alcanza.
    categorias = ordenar_seleccion(por_categoria.items(), clave=lambda par: par[1],
                                   descendente=True)
    if not categorias:
        lineas.append("  (sin gastos)")
    for categoria, centavos in categorias:
        lineas.append(f"  {categoria:<16} Bs {dinero(centavos)}")

    if elegidos:
        # Muchos movimientos: merge sort (O(n log n)).
        ordenados = merge_sort(elegidos, clave=lambda m: m[
            "centavos" if orden == "monto" else "fecha"], descendente=True)
        lineas += ["", f"Movimientos ordenados por {orden} (mayor primero, máximo 5):"]
        for m in ordenados[:5]:
            lineas.append(f"  {m['fecha']}  {m['tipo']:<8} {m['categoria']:<16} "
                          f"Bs {dinero(m['centavos'])}  {m['descripcion']}".rstrip())

    if buscar_centavos is not None:
        # La búsqueda binaria exige una lista ordenada de menor a mayor por monto.
        por_monto = merge_sort(elegidos, clave=lambda m: m["centavos"])
        posicion = busqueda_binaria(por_monto, buscar_centavos,
                                    clave=lambda m: m["centavos"])
        lineas.append("")
        if posicion >= 0:
            m = por_monto[posicion]
            lineas.append(f"Búsqueda binaria de Bs {dinero(buscar_centavos)}: "
                          f"encontrado -> {m['fecha']} {m['categoria']} {m['descripcion']}"
                          .rstrip())
        else:
            lineas.append(f"Búsqueda binaria de Bs {dinero(buscar_centavos)}: "
                          "no hay ningún movimiento con ese monto.")
    return "\n".join(lineas)


def huella_archivo(ruta):
    """SHA-256 del archivo, en hexadecimal (S2: hash; S4: archivos y hexadecimal).

    Sirve para comprobar que un CSV exportado no cambió. Se lee por bloques.
    """
    resumen = hashlib.sha256()
    with open(ruta, "rb") as archivo:
        for bloque in iter(lambda: archivo.read(65536), b""):
            resumen.update(bloque)
    return resumen.hexdigest()


def comparar_algoritmos(cantidad, semilla=1):
    """Mide cuánto tardan selección y merge sort en ordenar los mismos números.

    Devuelve un diccionario con los segundos de cada uno. Sirve para ver la
    diferencia entre O(n²) y O(n log n).
    """
    azar = random.Random(semilla)
    numeros = [azar.randint(0, 100_000) for _ in range(cantidad)]
    tiempos = {}
    for nombre, funcion in (("seleccion", ordenar_seleccion), ("merge", merge_sort),
                            ("sorted", sorted)):
        inicio = time.perf_counter()
        resultado = funcion(numeros)
        tiempos[nombre] = time.perf_counter() - inicio
        assert resultado == sorted(numeros)
    return tiempos
