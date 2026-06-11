from __future__ import annotations

import hashlib


class Embedder:
    """Text to vector embedding using deterministic hash."""

    def __init__(self, dimension: int = 128) -> None:
        self._dimension = dimension

    def embed(self, text: str) -> list[float]:
        h = hashlib.sha256(text.encode()).digest()
        vals = []
        for i in range(self._dimension):
            b = h[i % len(h)]
            vals.append((b / 127.5) - 1.0)
        return vals

    @property
    def dimension(self) -> int:
        return self._dimension
