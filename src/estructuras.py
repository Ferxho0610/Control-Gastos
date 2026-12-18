# Desarrollado con ayuda de Claude (Anthropic). Uso de IA declarado según las reglas del proyecto final de CS50.
"""Estructuras de datos escritas a mano (CS50, semana 5).

En Python no hay punteros: cada nodo guarda una *referencia* al siguiente, y
None hace el papel de NULL. La memoria la libera Python solo.
"""


class Nodo:
    """Un eslabón de la lista: guarda un dato y apunta al siguiente nodo."""

    def __init__(self, clave, valor, siguiente=None):
        self.clave = clave
        self.valor = valor
        self.siguiente = siguiente


class ListaEnlazada:
    """Lista de nodos encadenados. Insertar al inicio es O(1); buscar es O(n)."""

    def __init__(self):
        self.inicio = None
        self._largo = 0

    def insertar_al_inicio(self, clave, valor):
        self.inicio = Nodo(clave, valor, self.inicio)
        self._largo += 1

    def buscar(self, clave):
        """Devuelve el nodo con esa clave, o None si no está."""
        actual = self.inicio
        while actual is not None:
            if actual.clave == clave:
                return actual
            actual = actual.siguiente
        return None

    def __iter__(self):
        actual = self.inicio
        while actual is not None:
            yield actual
            actual = actual.siguiente

    def __len__(self):
        return self._largo


class TablaHash:
    """Tabla hash con encadenamiento: cada cubeta es una lista enlazada.

    Se usa para sumar montos por categoría. La función hash convierte el texto
    en un número de cubeta; si dos claves caen en la misma (colisión), quedan
    encadenadas en esa lista.
    """

    def __init__(self, cubetas=16):
        self.cubetas = [ListaEnlazada() for _ in range(cubetas)]
        self._cantidad = 0

    def _indice(self, clave):
        numero = 0
        for letra in clave:
            numero = (numero * 31 + ord(letra)) % len(self.cubetas)
        return numero

    def sumar(self, clave, cantidad):
        """Suma `cantidad` a la clave; si no existía, la crea con ese valor."""
        lista = self.cubetas[self._indice(clave)]
        nodo = lista.buscar(clave)
        if nodo is not None:
            nodo.valor += cantidad
        else:
            lista.insertar_al_inicio(clave, cantidad)
            self._cantidad += 1

    def obtener(self, clave, defecto=0):
        nodo = self.cubetas[self._indice(clave)].buscar(clave)
        return defecto if nodo is None else nodo.valor

    def items(self):
        """Lista de pares (clave, valor), en el orden de las cubetas."""
        return [(nodo.clave, nodo.valor) for cubeta in self.cubetas for nodo in cubeta]

    def __len__(self):
        return self._cantidad


class Pila:
    """Pila (LIFO): lo último que entra es lo primero que sale.

    Se usa para deshacer eliminaciones: la última borrada es la primera en volver.
    """

    def __init__(self):
        self.tope = None
        self._largo = 0

    def apilar(self, valor):
        self.tope = Nodo(None, valor, self.tope)
        self._largo += 1

    def desapilar(self):
        if self.tope is None:
            raise IndexError("La pila está vacía.")
        valor = self.tope.valor
        self.tope = self.tope.siguiente
        self._largo -= 1
        return valor

    def __len__(self):
        return self._largo
