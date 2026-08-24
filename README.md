# Patio de contenedores — Pilas (LIFO)

Caso de estudio de la vida real para la estructura de datos **pila**, con backend en
Python y frontend en HTML + Tailwind.

## El caso

En un puerto los contenedores se apilan en bahías. Para sacar uno que quedó enterrado
hay que remover físicamente los que tiene encima y reubicarlos en otra bahía: esos
movimientos extra se llaman **re-manipuleos** y son el costo real de la operación
portuaria.

La pila acá no es una metáfora, es la física del patio: **lo último que entra es lo
primero que puede salir**. Por eso la estructura correcta es una pila y no una cola.

## Cómo correrlo

```bash
python3 servidor.py
```

Y abrir <http://localhost:8000>. Solo usa la librería estándar de Python, no hay nada
que instalar.

## Qué demuestra

| Se despacha | Movimientos | Re-manipuleos |
|---|---|---|
| el contenedor del **tope** | 1 | 0 |
| el contenedor del **fondo** | 4 | 3 |

Mismo patio y misma orden: el costo lo decide la posición dentro de la pila.

## Estructura

- `patio.py` — la estructura de datos y la lógica
  - `Pila`: `push`, `pop`, `peek`, `esta_vacia`, `esta_llena`, `__len__`. La lista
    interna está encapsulada, nadie la indexa desde afuera.
  - `Patio.despachar()`: destapa con `pop`, reubica con `push` y cuenta re-manipuleos.
    Verifica que haya espacio **antes** de hacer `pop`, para que ningún contenedor
    quede en el aire si el patio está lleno.
- `servidor.py` — API JSON con `http.server` (`/api/estado`, `/api/descargar`,
  `/api/despachar`, `/api/reiniciar`)
- `index.html` — interfaz con Tailwind y JavaScript
