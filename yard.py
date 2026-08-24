"""
Container yard: a real-world case study for the STACK (LIFO).

In a port, containers are piled up in bays. To pull out one that ended up buried,
the ones on top must be physically removed and relocated: those extra moves are
called REHANDLES, and they are the real cost of the operation.

The stack is not a metaphor here, it is the physics of the yard: the last container
in is the first one that can come out.

This file holds only the data structure and the logic. The interface lives in
index.html, and server.py connects the two.
"""

import random


class Stack:
    """LIFO stack with an optional height limit. The inner list stays private."""

    def __init__(self, limit=None):
        self._items = []
        self.limit = limit

    def push(self, item):
        if self.is_full():
            raise OverflowError("The bay is full")
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError("Cannot pull a container out of an empty bay")
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("An empty bay has no container on top")
        return self._items[-1]

    def is_empty(self):
        return len(self._items) == 0

    def is_full(self):
        return self.limit is not None and len(self._items) >= self.limit

    def items(self):
        """Bottom-to-top copy, for rendering only."""
        return tuple(self._items)

    def __len__(self):
        return len(self._items)


class Container:
    COLORS = {
        "Cartagena": "#2563eb",
        "Rotterdam": "#e0562d",
        "Shanghai": "#16a34a",
        "Panama": "#9333ea",
    }

    def __init__(self, code, destination):
        self.code = code
        self.destination = destination

    @property
    def color(self):
        return self.COLORS.get(self.destination, "#64748b")

    def to_dict(self):
        return {"code": self.code, "destination": self.destination, "color": self.color}

    def __str__(self):
        return f"{self.code} -> {self.destination}"


class Yard:
    MAX_HEIGHT = 5

    def __init__(self, bay_count=4):
        self.bays = [Stack(self.MAX_HEIGHT) for _ in range(bay_count)]
        self.moves = 0
        self.rehandles = 0

    def locate(self, code):
        """(bay index, height) of the container, or None when it is not here."""
        for i, bay in enumerate(self.bays):
            for height, container in enumerate(bay.items()):
                if container.code == code:
                    return i, height
        return None

    def unload(self, container, index):
        if not 0 <= index < len(self.bays):
            raise ValueError(f"Bay {index + 1} does not exist")
        if self.locate(container.code) is not None:
            raise ValueError(f"{container.code} is already in the yard")
        self.bays[index].push(container)
        self.moves += 1
        return f"unloaded {container.code} into bay {index + 1}"

    def _bay_with_space(self, exclude):
        """The emptiest bay other than the one being dug out."""
        options = [i for i, b in enumerate(self.bays) if i != exclude and not b.is_full()]
        if not options:
            return None
        return min(options, key=lambda i: len(self.bays[i]))

    def dispatch(self, code):
        """Ship a container out. If it is buried, dig it out first: that costs."""
        position = self.locate(code)
        if position is None:
            raise ValueError(f"There is no container {code} in the yard")

        index, height = position
        bay = self.bays[index]
        on_top = len(bay) - 1 - height
        log = []

        for _ in range(on_top):
            # space is checked BEFORE popping: pull a container out with nowhere
            # to put it and it would be left hanging in mid-air.
            target = self._bay_with_space(exclude=index)
            if target is None:
                raise RuntimeError(
                    f"Nowhere to relocate what covers {code}: the yard is full"
                )
            moved = bay.pop()
            self.bays[target].push(moved)
            self.moves += 1
            self.rehandles += 1
            log.append(f"rehandle: {moved.code} from bay {index + 1} to bay {target + 1}")

        shipped = bay.pop()
        self.moves += 1
        log.append(f"DISPATCHED {shipped.code} bound for {shipped.destination}")
        return log

    def to_dict(self):
        """Full state for the frontend."""
        return {
            "maxHeight": self.MAX_HEIGHT,
            "moves": self.moves,
            "rehandles": self.rehandles,
            "bays": [[c.to_dict() for c in b.items()] for b in self.bays],
        }


def sample_yard():
    """Pre-loaded yard, so the demo can start without stacking anything by hand."""
    yard = Yard()
    destinations = list(Container.COLORS)
    n = 1
    for index, amount in enumerate([4, 3, 4, 2]):
        for _ in range(amount):
            yard.unload(Container(f"MSKU{n:03d}", random.choice(destinations)), index)
            n += 1
    yard.moves = 0  # pre-loading does not count as work done in this shift
    return yard
