"""
Patio de contenedores: caso real de PILA (LIFO).

En un puerto los contenedores se apilan en bahias. Para sacar uno que quedo
enterrado hay que remover fisicamente los que tiene encima y reubicarlos: eso
son los RE-MANIPULEOS, el costo real de la operacion. La pila no es una
metafora aca, es la fisica del patio: lo ultimo que entra es lo primero que
puede salir.

Este archivo es SOLO la estructura de datos y la logica. La interfaz vive en
index.html y servidor.py la conecta.
"""

import random


class Pila:
    """Pila LIFO con tope opcional. La lista interna no se toca desde afuera."""

    def __init__(self, limite=None):
        self._items = []
        self.limite = limite

    def push(self, item):
        if self.esta_llena():
            raise OverflowError("La bahia esta llena")
        self._items.append(item)

    def pop(self):
        if self.esta_vacia():
            raise IndexError("No se puede sacar de una bahia vacia")
        return self._items.pop()

    def peek(self):
        if self.esta_vacia():
            raise IndexError("No hay nada en el tope de una bahia vacia")
        return self._items[-1]

    def esta_vacia(self):
        return len(self._items) == 0

    def esta_llena(self):
        return self.limite is not None and len(self._items) >= self.limite

    def items(self):
        """Copia de abajo hacia arriba, solo para dibujar."""
        return tuple(self._items)

    def __len__(self):
        return len(self._items)


class Contenedor:
    COLORES = {
        "Cartagena": "#2563eb",
        "Rotterdam": "#e0562d",
        "Shanghai": "#16a34a",
        "Panama": "#9333ea",
    }

    def __init__(self, codigo, destino):
        self.codigo = codigo
        self.destino = destino

    @property
    def color(self):
        return self.COLORES.get(self.destino, "#64748b")

    def a_dict(self):
        return {"codigo": self.codigo, "destino": self.destino, "color": self.color}

    def __str__(self):
        return f"{self.codigo} -> {self.destino}"


class Patio:
    ALTURA_MAX = 5

    def __init__(self, n_bahias=4):
        self.bahias = [Pila(self.ALTURA_MAX) for _ in range(n_bahias)]
        self.movimientos = 0
        self.remanipuleos = 0

    def ubicacion(self, codigo):
        """(indice de bahia, altura) del contenedor, o None si no esta."""
        for i, bahia in enumerate(self.bahias):
            for altura, cont in enumerate(bahia.items()):
                if cont.codigo == codigo:
                    return i, altura
        return None

    def descargar(self, contenedor, indice):
        if not 0 <= indice < len(self.bahias):
            raise ValueError(f"La bahia {indice + 1} no existe")
        if self.ubicacion(contenedor.codigo) is not None:
            raise ValueError(f"{contenedor.codigo} ya esta en el patio")
        self.bahias[indice].push(contenedor)
        self.movimientos += 1
        return f"descargado {contenedor.codigo} en la bahia {indice + 1}"

    def _bahia_con_espacio(self, excluir):
        """La bahia menos llena que no sea la que estamos destapando."""
        candidatas = [
            i for i, b in enumerate(self.bahias) if i != excluir and not b.esta_llena()
        ]
        if not candidatas:
            return None
        return min(candidatas, key=lambda i: len(self.bahias[i]))

    def despachar(self, codigo):
        """Saca un contenedor. Si esta enterrado, primero destapa: eso cuesta."""
        pos = self.ubicacion(codigo)
        if pos is None:
            raise ValueError(f"No hay ningun contenedor {codigo} en el patio")

        indice, altura = pos
        bahia = self.bahias[indice]
        encima = len(bahia) - 1 - altura
        bitacora = []

        for _ in range(encima):
            # se mira el espacio ANTES de sacarlo: si lo sacamos y no hay donde
            # ponerlo, el contenedor queda en el aire.
            destino = self._bahia_con_espacio(excluir=indice)
            if destino is None:
                raise RuntimeError(
                    f"No hay donde reubicar lo que tapa a {codigo}: el patio esta lleno"
                )
            movido = bahia.pop()
            self.bahias[destino].push(movido)
            self.movimientos += 1
            self.remanipuleos += 1
            bitacora.append(
                f"re-manipuleo: {movido.codigo} de la bahia {indice + 1}"
                f" a la bahia {destino + 1}"
            )

        salido = bahia.pop()
        self.movimientos += 1
        bitacora.append(f"DESPACHADO {salido.codigo} con destino {salido.destino}")
        return bitacora

    def a_dict(self):
        """Estado completo para el frontend."""
        return {
            "alturaMax": self.ALTURA_MAX,
            "movimientos": self.movimientos,
            "remanipuleos": self.remanipuleos,
            "bahias": [[c.a_dict() for c in b.items()] for b in self.bahias],
        }


def patio_de_ejemplo():
    """Patio precargado para poder demostrar sin cargar nada a mano."""
    patio = Patio()
    destinos = list(Contenedor.COLORES)
    n = 1
    for indice, cantidad in enumerate([4, 3, 4, 2]):
        for _ in range(cantidad):
            patio.descargar(Contenedor(f"MSKU{n:03d}", random.choice(destinos)), indice)
            n += 1
    patio.movimientos = 0  # la precarga no cuenta como operacion del turno
    return patio
