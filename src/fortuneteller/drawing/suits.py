"""The suits' marks: cups for hearts, swords for spades, coins for diamonds, wands for clubs.

Each is one solid shape (a coin has a ring in it as well), so a small one still reads and
a table of them draws quickly. The shapes differ as well as the colours.
"""

from __future__ import annotations

from math import cos, pi, sin

from cardkit.cards import Suit
from sketchkit.sketch import XY, Sketch


def _mirrored(half: tuple[tuple[float, float], ...]) -> tuple[tuple[float, float], ...]:
    """Return a whole outline from its right ``half``, top to bottom."""
    return half + tuple((-x, y) for x, y in reversed(half))


CUP = _mirrored(((0.95, -0.95), (0.8, -0.15), (0.2, 0.3), (0.2, 0.7), (0.65, 1.0)))
SWORD = _mirrored(((0.0, -1.15), (0.26, -0.8), (0.22, 0.3), (0.75, 0.3), (0.75, 0.58),
                   (0.17, 0.58), (0.17, 1.1)))  # fmt: skip
STAR_AT = (0.3, -0.42)


def star(points: int, outer: float, inner: float, turn: float = 0.0) -> list[tuple[float, float]]:
    """Return a star's outline round (0, 0): ``points`` tips ``outer`` out, dips ``inner``."""
    return [
        (sin(turn + n * pi / points) * reach, -cos(turn + n * pi / points) * reach)
        for n in range(points * 2)
        for reach in ((inner if n % 2 else outer),)
    ]


WAND = tuple((x + STAR_AT[0], y + STAR_AT[1]) for x, y in star(5, 0.75, 0.33))
STICK = ((0.16, -0.1), (0.4, 0.08), (-0.6, 1.12), (-0.84, 0.94))


def mark(sketch: Sketch, suit: Suit, at: XY, size: float, *, ink: str, on: str) -> None:
    """Draw ``suit``'s mark centred ``at`` a point, ``size`` from middle to edge.

    It's in ``ink``; ``on`` is what it's drawn on, which shows through a coin's ring.
    """
    if suit is Suit.DIAMONDS:
        sketch.circle(at, size * 0.92, fill=ink)
        sketch.circle(at, size * 0.5, line=on)
        return
    outlines = {Suit.HEARTS: (CUP,), Suit.SPADES: (SWORD,), Suit.CLUBS: (WAND, STICK)}
    for outline in outlines[suit]:
        sketch.shape([XY(at.x + a * size, at.y + b * size) for a, b in outline], fill=ink)
