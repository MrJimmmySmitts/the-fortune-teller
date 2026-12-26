"""Stars: on the card backs, and round the ending."""

from __future__ import annotations

from math import cos, pi, sin


def star(points: int, outer: float, inner: float, turn: float = 0.0) -> list[tuple[float, float]]:
    """Return a star's outline round (0, 0): ``points`` tips ``outer`` out, dips ``inner``."""
    return [
        (sin(turn + n * pi / points) * reach, -cos(turn + n * pi / points) * reach)
        for n in range(points * 2)
        for reach in ((inner if n % 2 else outer),)
    ]
