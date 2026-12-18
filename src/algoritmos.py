# Desarrollado con ayuda de Claude (Anthropic). Uso de IA declarado según las reglas del proyecto final de CS50.
"""Búsqueda y ordenamiento escritos a mano (CS50, semana 3).

Todas las funciones reciben una `clave`: una función que dice por qué valor
comparar cada elemento (por ejemplo, el monto de un movimiento).
"""


def _va_antes(a, b, descendente):
    """True si el valor `a` debe ir estrictamente antes que `b`."""
    return a > b if descendente else a < b


def busqueda_lineal(lista, objetivo, clave=lambda x: x):
    """Revisa uno por uno. Peor caso O(n). Devuelve el índice o -1."""
    for posicion, elemento in enumerate(lista):
        if clave(elemento) == objetivo:
            return posicion
    return -1


def busqueda_binaria(lista, objetivo, clave=lambda x: x):
    """Descarta la mitad en cada vuelta: O(log n).

    La lista DEBE estar ordenada de menor a mayor por `clave`.
    Devuelve el índice o -1.
    """
    bajo = 0
    alto = len(lista) - 1
    while bajo <= alto:
        medio = (bajo + alto) // 2
        valor = clave(lista[medio])
        if valor == objetivo:
            return medio
        if valor < objetivo:
            bajo = medio + 1
        else:
            alto = medio - 1
    return -1


def ordenar_seleccion(lista, clave=lambda x: x, descendente=False):
    """Ordenamiento por selección: en cada vuelta lleva el mejor al frente.

    Son dos bucles anidados, así que cuesta O(n²): sirve con pocos elementos.
    Devuelve una lista nueva y no modifica la original.
    """
    resultado = list(lista)
    for i in range(len(resultado) - 1):
        elegido = i
        for j in range(i + 1, len(resultado)):
            if _va_antes(clave(resultado[j]), clave(resultado[elegido]), descendente):
                elegido = j
        if elegido != i:
            resultado[i], resultado[elegido] = resultado[elegido], resultado[i]
    return resultado


def merge_sort(lista, clave=lambda x: x, descendente=False):
    """Merge sort recursivo: O(n log n).

    Divide la lista a la mitad, ordena cada mitad (recursión) y las mezcla.
    Es estable: los elementos iguales conservan su orden original.
    Devuelve una lista nueva.
    """
    if len(lista) <= 1:  # caso base: ya está ordenada
        return list(lista)
    medio = len(lista) // 2
    izquierda = merge_sort(lista[:medio], clave, descendente)
    derecha = merge_sort(lista[medio:], clave, descendente)
    return _mezclar(izquierda, derecha, clave, descendente)


def _mezclar(izquierda, derecha, clave, descendente):
    """Mezcla dos listas ya ordenadas en una sola ordenada."""
    resultado = []
    i = j = 0
    while i < len(izquierda) and j < len(derecha):
        # Solo se toma de la derecha si va ESTRICTAMENTE antes: eso la hace estable.
        if _va_antes(clave(derecha[j]), clave(izquierda[i]), descendente):
            resultado.append(derecha[j])
            j += 1
        else:
            resultado.append(izquierda[i])
            i += 1
    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado
