"""The table round the cards: the places for them, the buttons, the deal's number, the end."""

from __future__ import annotations

from recordkit.words import clock_text
from sketchkit.palette import mix
from sketchkit.sketch import XY, Sketch

from fortuneteller.drawing import shades
from fortuneteller.drawing.backs import ROUND
from fortuneteller.drawing.suits import mark, star
from fortuneteller.layout import Box, Button
from fortuneteller.places import SUITS, Kind, Place
from fortuneteller.reading import Reading


def draw_spot(sketch: Sketch, game: Reading, place: Place) -> None:
    """Draw where the pile at ``place`` goes: a home's suit, or the stock's turn round."""
    colours = sketch.colours
    box = game.layout.box(game.layout.spots[place])
    line = shades.spot(colours)
    sketch.box(box.left, box.top, box.width, box.height, line=line, radius=box.width * ROUND)
    x, y = box.middle
    if place.kind is Kind.HOME:
        suit = SUITS[place.number]
        mark(sketch, suit, XY(x, y), box.height * 0.16, ink=line, on=shades.cloth(colours))
    elif place.kind is Kind.STOCK:
        sketch.circle(XY(x, y), box.width * 0.24, line=line)


def draw_glow(sketch: Sketch, box: Box, colour: str) -> None:
    """Light the card in ``box``: a rim of ``colour`` round it, drawn before the card."""
    rim = box.width * 0.055
    sketch.box(box.left - rim, box.top - rim, box.width + 2 * rim, box.height + 2 * rim,
               fill=colour, radius=box.width * ROUND + rim)  # fmt: skip


def draw_buttons(sketch: Sketch, game: Reading) -> None:
    """Draw the buttons, Hint turning to Finish once it can be, and the deal's number."""
    colours = sketch.colours
    size = 3.3 if game.layout.upright else 2.9
    for button, box in game.layout.buttons.items():
        words, under, strong = button.value, "", False
        live = not game.over and not game.finishing
        if button in {Button.UNDO, Button.RESTART}:
            live = live and bool(game.past)
        elif button is Button.HINT and game.finish and not game.over:
            words, strong = "Finish", not game.finishing
        elif button is Button.BACKS:
            under, coming = game.back.name, game.teller.next_back
            if len(game.teller.backs) == 1 and coming is not None:
                under, live = f"New at level {coming.level}", False
        _button(sketch, box, words, under, size, live=live, strong=strong)
    sketch.text(*game.layout.said, f"Deal {game.deal}", colour=colours.muted,
                points=sketch.points(size))  # fmt: skip


def _button(
    sketch: Sketch, box: Box, words: str, under: str, size: float, *, live: bool, strong: bool
) -> None:
    colours = sketch.colours
    fill = colours.primary if strong else colours.raised if live else shades.cloth(colours)
    ink = colours.on_primary if strong else colours.text if live else colours.muted
    sketch.box(box.left, box.top, box.width, box.height, fill=fill, radius=1.6,
               line=colours.primary if live or strong else colours.border)  # fmt: skip
    x, y = box.middle
    lift = size * 0.62 if under else 0.0
    sketch.text(x, y - lift, words, colour=ink, bold=True, points=sketch.points(size))
    if under:
        sketch.text(x, y + lift, under, colour=colours.muted, points=sketch.points(size * 0.9))


def draw_ending(sketch: Sketch, game: Reading) -> None:
    """Draw the end of a reading: a sun over the bare table, and how it went."""
    colours = sketch.colours
    layout = game.layout
    lefts = [spot.x for spot in layout.spots.values()]
    x = (min(lefts) + max(lefts) + layout.card.x) / 2
    top = layout.spots[Place(Kind.COLUMN, 0)].y
    size = layout.card.y
    y = top + size * 0.95
    gold = colours.amber
    sketch.shape([XY(x + a, y + b) for a, b in star(16, size * 0.8, size * 0.52)], fill=gold)
    sketch.circle(XY(x, y), size * 0.44, fill=shades.cloth(colours))
    for n, suit in enumerate(SUITS):
        ink = colours.text if n % 2 else mix(colours.red, colours.text, shades.RED_TO_TEXT)
        across, down = ((-1, -1), (1, -1), (-1, 1), (1, 1))[n]
        at = XY(x + across * size * 0.17, y + down * size * 0.17)
        mark(sketch, suit, at, size * 0.11, ink=ink, on=shades.cloth(colours))
    line = y + size * 1.05
    sketch.text(x, line, "Every card is home", bold=True, points=sketch.points(size * 0.27))
    said = f"{clock_text(game.seconds)}  ·  {game.moved:,} moves"
    sketch.text(x, line + size * 0.34, said, colour=colours.muted,
                points=sketch.points(size * 0.2))  # fmt: skip
