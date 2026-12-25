"""How the teller's cards and table look: :class:`TarotLook`, for cardkit to draw them with."""

from __future__ import annotations

from cardkit.cards import Card
from cardkit.look import CardLook
from cardkit.table import Spot
from hudkit.place import Box
from sketchkit.palette import Palette
from sketchkit.sketch import XY, Sketch

from fortuneteller.drawing import shades
from fortuneteller.drawing.backs import ROUND, draw_back
from fortuneteller.drawing.faces import draw_face
from fortuneteller.drawing.suits import mark
from fortuneteller.games import SUITS


class TarotLook(CardLook):
    """A tarot deck's suits, gilt backs, and a tinted cloth."""

    round = ROUND

    def __init__(self, key: str) -> None:
        """Turn the cards' backs to the one called ``key``."""
        self.key = key

    def cloth(self, colours: Palette) -> str:
        """Return the table's cloth."""
        return shades.cloth(colours)

    def face(self, sketch: Sketch, card: Card, box: Box, *, covered: bool) -> None:
        """Draw ``card`` face up."""
        draw_face(sketch, card, box, covered=covered)

    def back(self, sketch: Sketch, box: Box, *, covered: bool) -> None:
        """Draw a card face down."""
        draw_back(sketch, self.key, box, covered=covered)

    def spot(self, sketch: Sketch, spot: Spot, box: Box) -> None:
        """Draw where a pile goes: a home's suit, or the stock's turn round."""
        colours = sketch.colours
        line = shades.spot(colours)
        sketch.box(*box.sides, line=line, radius=box.width * ROUND)
        middle = XY(*box.centre)
        if spot.kind == "home":
            suit = SUITS[spot.number]
            mark(sketch, suit, middle, box.height * 0.16, ink=line, on=shades.cloth(colours))
        elif spot.kind == "stock":
            sketch.circle(middle, box.width * 0.24, line=line)
