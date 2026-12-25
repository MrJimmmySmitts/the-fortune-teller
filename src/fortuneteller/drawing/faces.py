"""The cards' faces: the rank and suit along the top, where they show in a column, and the art.

An ace to a ten has its mark large; a jack, queen or king has it on a gold panel under a
crown, taller for each rank.
"""

from __future__ import annotations

from cardkit.cards import JACK, QUEEN, Card
from hudkit.place import Box
from sketchkit.sketch import XY, Sketch

from fortuneteller.drawing import shades
from fortuneteller.drawing.backs import ROUND
from fortuneteller.drawing.suits import mark

INDEX_AT = 0.15  # how far down the rank and the small mark sit, of the card's height
ART_AT = 0.64  # and the large mark
RANK_SIZE = 0.23  # the rank's height


def _crown(sketch: Sketch, rank: int, at: XY, size: float, ink: str) -> None:
    """Draw a jack's cap, a queen's coronet or a king's crown, its band ``at`` a point."""
    if rank == JACK:
        tips: tuple[tuple[float, float], ...] = ((-0.9, -0.15), (0.0, -0.75), (0.9, -0.15))
    elif rank == QUEEN:
        tips = ((-1.0, -0.7), (-0.5, -0.25), (0.0, -0.95), (0.5, -0.25), (1.0, -0.7))
    else:
        tips = ((-1.1, -1.0), (-0.75, -0.35), (-0.45, -1.1), (0.0, -0.35), (0.45, -1.1),
                (0.75, -0.35), (1.1, -1.0))  # fmt: skip
    outline = [(-0.85, 0.2), *tips, (0.85, 0.2)]
    sketch.shape([XY(at.x + a * size, at.y + b * size) for a, b in outline], fill=ink)


def draw_face(sketch: Sketch, card: Card, box: Box, *, covered: bool = False) -> None:
    """Draw ``card`` face up in ``box``: only its top, if the next card ``covered`` it."""
    if card.suit is None:
        return  # (a joker: no solitaire here has one)
    colours = sketch.colours
    face, ink = shades.face(colours), shades.ink(card, colours)
    width, height = box.width, box.height
    sketch.box(*box.sides, fill=face, line=shades.edge(colours),
               radius=width * ROUND)  # fmt: skip
    top = box.y + height * INDEX_AT
    sketch.text(box.x + width * 0.27, top, card.letter, colour=ink, bold=True,
                points=sketch.points(height * RANK_SIZE))  # fmt: skip
    mark(sketch, card.suit, XY(box.x + width * 0.76, top), height * 0.085, ink=ink, on=face)
    if covered:
        return
    x, y = box.x + width / 2, box.y + height * ART_AT
    if card.court:
        robe = shades.robe(colours)
        sketch.box(box.x + width * 0.14, box.y + height * 0.31, width * 0.72, height * 0.61,
                   fill=robe, radius=width * 0.05)  # fmt: skip
        _crown(sketch, card.rank, XY(x, box.y + height * 0.47), height * 0.12, ink)
        mark(sketch, card.suit, XY(x, box.y + height * 0.71), height * 0.135, ink=ink, on=robe)
    else:
        mark(sketch, card.suit, XY(x, y), height * 0.18, ink=ink, on=face)
