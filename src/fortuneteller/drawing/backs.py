"""The card backs: one for each :data:`~fortuneteller.teller.BACKS`, a gilt sign on its colour."""

from __future__ import annotations

from collections.abc import Callable
from math import cos, sin

from sketchkit.sketch import XY, Sketch

from fortuneteller.drawing import shades
from fortuneteller.drawing.suits import star
from fortuneteller.layout import Box
from fortuneteller.teller import COMET, EYE, MOON, ORRERY, STARS, SUN, Back

ROUND = 0.09  # how round a card's corners are, as a share of its width


def _star(sketch: Sketch, at: XY, points: int, size: float, gilt: str) -> None:
    outline = star(points, size, size * 0.42)
    sketch.shape([XY(at.x + a, at.y + b) for a, b in outline], fill=gilt)


def _stars(sketch: Sketch, at: XY, size: float, gilt: str, _under: str) -> None:
    _star(sketch, at, 5, size * 0.62, gilt)
    for across, down in ((-0.62, -1.0), (0.62, -1.0), (-0.62, 1.0), (0.62, 1.0)):
        _star(sketch, XY(at.x + across * size, at.y + down * size), 5, size * 0.27, gilt)


def _moon(sketch: Sketch, at: XY, size: float, gilt: str, under: str) -> None:
    sketch.circle(at, size * 0.72, fill=gilt)
    sketch.circle(XY(at.x + size * 0.32, at.y - size * 0.12), size * 0.58, fill=under)
    _star(sketch, XY(at.x + size * 0.38, at.y - size * 0.1), 5, size * 0.24, gilt)


def _sun(sketch: Sketch, at: XY, size: float, gilt: str, under: str) -> None:
    sketch.shape([XY(at.x + a, at.y + b) for a, b in star(12, size, size * 0.62)], fill=gilt)
    sketch.circle(at, size * 0.45, line=under)


def _eye(sketch: Sketch, at: XY, size: float, gilt: str, under: str) -> None:
    lids = ((-0.95, 0.0), (-0.4, -0.5), (0.4, -0.5), (0.95, 0.0), (0.4, 0.5), (-0.4, 0.5))
    sketch.shape([XY(at.x + a * size, at.y + b * size) for a, b in lids], fill=gilt, smooth=True)
    sketch.circle(at, size * 0.38, fill=under)
    sketch.circle(at, size * 0.15, fill=gilt)


def _comet(sketch: Sketch, at: XY, size: float, gilt: str, _under: str) -> None:
    head = XY(at.x + size * 0.35, at.y - size * 0.55)
    for lean in (-0.28, 0.0, 0.28):
        tail = XY(at.x - size * (0.55 - lean), at.y + size * (0.85 + lean * 0.8))
        sketch.line(head, tail, colour=gilt, width=max(sketch.pixels(size * 0.09), 1.0))
    _star(sketch, head, 6, size * 0.52, gilt)


def _orrery(sketch: Sketch, at: XY, size: float, gilt: str, _under: str) -> None:
    sketch.circle(at, size * 0.2, fill=gilt)
    for reach, turn in ((0.45, 0.8), (0.7, 2.9), (0.95, 5.0)):
        sketch.circle(at, size * reach, line=gilt)
        planet = XY(at.x + sin(turn) * size * reach, at.y - cos(turn) * size * reach)
        sketch.circle(planet, size * 0.12, fill=gilt)


Sign = Callable[[Sketch, XY, float, str, str], None]
SIGNS: dict[str, Sign] = {
    STARS.key: _stars,
    MOON.key: _moon,
    SUN.key: _sun,
    EYE.key: _eye,
    COMET.key: _comet,
    ORRERY.key: _orrery,
}


def draw_back(sketch: Sketch, back: Back, box: Box, *, covered: bool = False) -> None:
    """Draw a card face down in ``box``: its sign as well, unless a card ``covered`` it."""
    colours = sketch.colours
    fill, gilt = shades.back(back.key, colours), shades.gilt(colours)
    radius = box.width * ROUND
    sketch.box(box.left, box.top, box.width, box.height, fill=fill, line=colours.surface,
               radius=radius)  # fmt: skip
    if covered:
        return
    inset = box.width * 0.08
    sketch.box(box.left + inset, box.top + inset, box.width - 2 * inset, box.height - 2 * inset,
               line=gilt, radius=radius * 0.6)  # fmt: skip
    SIGNS[back.key](sketch, XY(*box.middle), box.width * 0.34, gilt, fill)
