"""Where everything sits on the table: the piles, each card in them, and the buttons.

A :class:`Layout` is made for a game's columns, wide for a computer (the buttons down the
right) or upright for a phone (along the bottom, in a thumb's reach). The rules of what's
under a click and the drawing both read it. No toolkit.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from functools import cache

from arcadekit.vector import Vec
from cardkit.fan import fan

from fortuneteller.places import SUITS, WASTE, Kind, Place, Table

RATIO = 1.42  # a card's height for its width
MARGIN = 2.0
UP_STEP = 0.3  # how much of a card shows past the next, of its height: face up, and down
DOWN_STEP = 0.14
WASTE_STEP = 0.42  # and of its width, of the turned cards side by side
WASTE_SHOWN = 3  # the turned cards seen


class Button(Enum):
    """The buttons on the table."""

    UNDO = "Undo"
    HINT = "Hint"
    RESTART = "Restart"
    BACKS = "Cards"


@dataclass(frozen=True)
class Box:
    """A rectangle in the game's units: where it starts, and how big it is."""

    left: float
    top: float
    width: float
    height: float

    @property
    def middle(self) -> tuple[float, float]:
        """Return its middle."""
        return self.left + self.width / 2, self.top + self.height / 2

    def holds(self, x: float, y: float) -> bool:
        """Return whether (``x``, ``y``) is in it."""
        return 0 <= x - self.left <= self.width and 0 <= y - self.top <= self.height

    def shared(self, other: Box) -> float:
        """Return the area it shares with ``other``."""
        across = min(self.left + self.width, other.left + other.width) - max(self.left, other.left)
        down = min(self.top + self.height, other.top + other.height) - max(self.top, other.top)
        return max(across, 0.0) * max(down, 0.0)


@dataclass(frozen=True)
class Layout:
    """The table's size, a card's, and where each pile and button is."""

    width: float
    height: float
    upright: bool
    card: Vec  # a card's width and height
    spots: dict[Place, Vec]  # each pile's top left corner
    bottom: float  # how far down the columns may reach
    buttons: dict[Button, Box]
    said: tuple[float, float]  # where the deal's number is written
    banner_at: float  # how far down the shell's notes sit

    def box(self, at: Vec) -> Box:
        """Return the card whose top left corner is ``at``."""
        return Box(at.x, at.y, self.card.x, self.card.y)

    def corners(self, table: Table, place: Place) -> list[Vec]:
        """Return the top left corner of each card in the pile at ``place``, bottom up."""
        pile, spot = table[place], self.spots[place]
        if place.kind is Kind.COLUMN:
            room = self.bottom - spot.y - self.card.y
            starts = fan(pile.down, len(pile.up), room, down_step=DOWN_STEP * self.card.y,
                         up_step=UP_STEP * self.card.y)  # fmt: skip
            return [Vec(spot.x, spot.y + start) for start in starts]
        if place == WASTE:
            hidden = max(len(pile) - WASTE_SHOWN, 0)
            step = WASTE_STEP * self.card.x
            return [Vec(spot.x + max(n - hidden, 0) * step, spot.y) for n in range(len(pile))]
        return [spot] * len(pile)

    def reach(self, table: Table, place: Place) -> Box:
        """Return where a card dropped lands on the pile at ``place``: all of a column."""
        spot = self.spots[place]
        if place.kind is not Kind.COLUMN:
            return self.box(spot)
        corners = self.corners(table, place)
        last = corners[-1].y if corners else spot.y
        return Box(spot.x, spot.y, self.card.x, last - spot.y + self.card.y)


def _spots(cells: int, columns: int, first: Vec, pitch: float, under: float) -> dict[Place, Vec]:
    """Return each pile's corner: the homes at the right, the stock or the cells at the left."""
    tops = [Place(Kind.CELL, n) for n in range(cells)] or [Place(Kind.STOCK), WASTE]
    homes = [Place(Kind.HOME, n) for n in range(len(SUITS))]
    spots = {place: Vec(first.x + n * pitch, first.y) for n, place in enumerate(tops)}
    away = columns - len(homes)
    spots |= {place: Vec(first.x + (away + n) * pitch, first.y) for n, place in enumerate(homes)}
    return spots | {Place(Kind.COLUMN, n): Vec(first.x + n * pitch, under) for n in range(columns)}


@cache
def layout_for(columns: int, cells: int, *, upright: bool = False) -> Layout:
    """Return the layout for a game of ``columns`` and ``cells``, wide or ``upright``."""
    if upright:
        width, height = 100.0, 150.0
        pitch = (width - 2 * MARGIN + 1.0) / columns
        card = Vec(pitch - 1.0, (pitch - 1.0) * RATIO)
        first = Vec(MARGIN, MARGIN)
        bar = height - MARGIN - 11.0
        each = (width - 2 * MARGIN - 3 * 1.5) / 4
        buttons = {
            button: Box(MARGIN + n * (each + 1.5), bar, each, 11.0)
            for n, button in enumerate(Button)
        }
        said = (width / 2, bar - 3.0)
        bottom = bar - 6.0
    else:
        width, height = 176.0, 96.0
        table = 148.0
        card = Vec(15.6, 15.6 * RATIO)
        pitch = 18.2
        first = Vec((table - pitch * columns + pitch - card.x) / 2, MARGIN)
        buttons = {
            button: Box(table + 2.0, 26.0 + n * 11.0, 24.0, 8.5) for n, button in enumerate(Button)
        }
        said = (table + 14.0, 8.0)
        bottom = height - MARGIN
    under = first.y + card.y + (4.0 if upright else 3.5)
    spots = _spots(cells, columns, first, pitch, under)
    return Layout(width, height, upright, card, spots, bottom, buttons, said,
                  banner_at=height * (0.8 if upright else 0.9))  # fmt: skip
