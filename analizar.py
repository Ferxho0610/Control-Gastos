# Desarrollado con ayuda de Claude (Anthropic). Uso de IA declarado según las reglas del proyecto final de CS50.
"""Analiza un CSV de movimientos desde la terminal.

Uso:
    python analizar.py archivo.csv [--mes AAAA-MM] [--orden monto|fecha] [--buscar MONTO]
    python analizar.py --benchmark N      (compara selección y merge sort con N números)

Los argumentos se leen a mano de sys.argv (CS50, semana 2).
"""
import sys

from src import analisis

USO = ("Uso: python analizar.py archivo.csv [--mes AAAA-MM] [--orden monto|fecha] "
       "[--buscar MONTO]\n     python analizar.py --benchmark N")


def main(argv):
    if len(argv) < 2:
        print(USO, file=sys.stderr)
        return 1

    if argv[1] == "--benchmark":
        if len(argv) != 3 or not argv[2].isdigit() or not 2 <= int(argv[2]) <= 20000:
            print("Indica un número de elementos entre 2 y 20000.", file=sys.stderr)
            return 1
        n = int(argv[2])
        t = analisis.comparar_algoritmos(n)
        print(f"Ordenar {n} números:")
        print(f"  Selección  (O(n²))      : {t['seleccion']:.4f} s")
        print(f"  Merge sort (O(n log n)) : {t['merge']:.4f} s")
        print(f"  sorted() de Python      : {t['sorted']:.4f} s")
        print(f"Merge sort fue {t['seleccion'] / t['merge']:.1f} veces más rápido "
              "que selección.")
        return 0

    ruta = argv[1]
    mes = None
    orden = "monto"
    buscar = None
    i = 2
    try:
        while i < len(argv):
            if argv[i] == "--mes" and i + 1 < len(argv):
                mes = argv[i + 1]
            elif argv[i] == "--orden" and i + 1 < len(argv):
                orden = argv[i + 1]
            elif argv[i] == "--buscar" and i + 1 < len(argv):
                buscar = analisis.parsear_centavos(argv[i + 1])
            else:
                print(USO, file=sys.stderr)
                return 1
            i += 2
        try:
            movimientos, ignoradas = analisis.leer_csv(ruta)
        except OSError:
            print(f"No se pudo abrir {ruta}.", file=sys.stderr)
            return 1
        for numero in ignoradas:
            print(f"Línea {numero} ignorada (formato inválido).", file=sys.stderr)
        print(analisis.generar_reporte(movimientos, ruta, mes, orden, buscar))
        print(f"\nSHA-256 del archivo: {analisis.huella_archivo(ruta)}")
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
