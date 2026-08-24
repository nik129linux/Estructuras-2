# Container Yard — Stacks (LIFO)

A real-world case study for the **stack** data structure, with a Python backend and an
HTML + Tailwind frontend.

## The case

In a port, containers are piled up in bays. To pull out one that ended up buried, the
ones sitting on top have to be physically removed and relocated to another bay. Those
extra moves are called **rehandles**, and they are the real cost of yard operations.

The stack is not a metaphor here, it is the physics of the yard: **the last container
in is the first one that can come out**. That is why the right structure is a stack and
not a queue.

## Running it

```bash
python3 server.py
```

Then open <http://localhost:8000>. It uses the Python standard library only, so there
is nothing to install.

## What it demonstrates

| Container dispatched | Moves | Rehandles |
|---|---|---|
| the one on **top** | 1 | 0 |
| the one at the **bottom** | 4 | 3 |

Same yard, same command: the cost is decided by the position inside the stack.

## Structure

- `yard.py` — the data structure and the logic
  - `Stack`: `push`, `pop`, `peek`, `is_empty`, `is_full`, `__len__`. The inner list is
    encapsulated, nothing outside the class indexes into it.
  - `Yard.dispatch()`: digs the container out with `pop`, relocates with `push` and
    counts rehandles. It checks for free space **before** popping, so no container is
    left hanging in mid-air when the yard is full.
- `server.py` — JSON API built on `http.server` (`/api/state`, `/api/unload`,
  `/api/dispatch`, `/api/reset`)
- `index.html` — Tailwind and JavaScript interface
