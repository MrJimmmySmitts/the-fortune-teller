"""The end of a reading: a sun over the bare table, and how it went."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cardkit.look import draw_suit
from cardkit.table import Spot
from hudkit.place import Box
from recordkit.words import clock_text
from sketchkit.palette import mix
from sketchkit.sketch import XY, Sketch

from fortuneteller.drawing import shades
from fortuneteller.drawing.stars import star
from fortuneteller.games import SUITS

if TYPE_CHECKING:
    from cardkit.game import SolitaireGame


def draw_ending(sketch: Sketch, box: Box, game: SolitaireGame) -> None:
    """Draw it where the columns were."""
    del box
    colours, layout = sketch.colours, game.top.layout
    lefts = [spot.x for spot in layout.spots.values()]
    x = (min(lefts) + max(lefts) + layout.card.x) / 2
    size = layout.card.y
    y = layout.spots[Spot("column")].y + size * 0.95
    gold = colours.amber
    sketch.shape([XY(x + a, y + b) for a, b in star(16, size * 0.8, size * 0.52)], fill=gold)
    sketch.circle(XY(x, y), size * 0.44, fill=shades.cloth(colours))
    for n, suit in enumerate(SUITS):
        ink = colours.text if n % 2 else mix(colours.red, colours.text, shades.RED_TO_TEXT)
        across, down = ((-1, -1), (1, -1), (-1, 1), (1, 1))[n]
        at = XY(x + across * size * 0.17, y + down * size * 0.17)
        draw_suit(sketch, suit, at, size * 0.11, ink)
    line = y + size * 1.05
    sketch.text(x, line, "Every card is home", bold=True, points=sketch.points(size * 0.27))
    said = f"{clock_text(game.seconds)}  ·  {game.moves:,} moves"
    sketch.text(x, line + size * 0.34, said, colour=colours.muted,
                points=sketch.points(size * 0.2))  # fmt: skip
