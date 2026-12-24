"""The game as arcadeshell's screens show it: :data:`SPEC` and :data:`PHONE` (no toolkit).

One :class:`~arcadeshell.spec.GameSpec` for the computer (the table wide, its buttons down
the side) and a copy for the phone (upright, the buttons along the bottom): the games to
play, the drawing, the keys and how to play. An app that brings the game into its own
makes a copy with :func:`dataclasses.replace`.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import replace

from arcadekit.core import Control
from arcadeshell.spec import GameSpec

from fortuneteller.drawing.game import draw_game
from fortuneteller.layout import layout_for
from fortuneteller.reading import Reading
from fortuneteller.teller import Teller
from fortuneteller.variants import VARIANTS


def make(seed: int, variant: str, teller: Teller | None = None) -> Reading:
    """Return a new game of ``variant``, laid out wide."""
    return Reading(seed, variant, teller)


def make_upright(seed: int, variant: str, teller: Teller | None = None) -> Reading:
    """Return a new game of ``variant``, laid out upright for a phone."""
    return Reading(seed, variant, teller, upright=True)


def says(game: Reading) -> str:
    """Return what's written over the table (``""``: nothing)."""
    if game.over:
        return ""  # (drawn on the table)
    if game.stuck:
        return "No moves left: Undo, or Restart"
    if game.no_hint:
        return "No useful move in sight: Undo a few"
    return ""


def moves(game: Reading) -> int:
    """Return the moves made, for the score bar."""
    return game.moved


def cards_home(game: Reading) -> str:
    """Return how many cards are home, for the score bar."""
    return str(game.table.home)


def look(game: Reading) -> Hashable:
    """Return what decides how the table looks: while cards glide, every step does."""
    return game.changes, game.ticks if game.glides else 0


KEYS: Mapping[str, Control] = {
    "Return": Control.ACTION,  # turn the stock (once it's over, a new game)
    "Enter": Control.ACTION,
    "Down": Control.DOWN,
    "D": Control.DOWN,
    "Z": Control.ALT,
    "Backspace": Control.ALT,
    "H": Control.USE,
    "F": Control.BOOST,
}
"""Enter or D turns the stock, Z undoes, H hints and F finishes."""

CONTROLS = (
    "Click a card to send it where it goes, or drag it  ·  right-click sends it home  ·  click"
    " the stock (or D) to turn it  ·  Z undoes, H hints, F finishes  ·  columns build down in"
    " turns of red and black, homes up from the ace"
)
"""How to play, on the desktop."""
KLONDIKE_HELP = (
    "Klondike: only a king goes on an empty column. Tap the stock to turn one card (Klondike 1)"
    " or three (Klondike 3), as many times round as you like."
)
FREECELL_HELP = (
    "FreeCell: every card is face up, and each of the four cells at the top left holds one card."
    " Any card goes on an empty column. The more cells and columns are free, the more cards"
    " move together."
)
TOUCH_HELP = (
    "Get every card home: four piles at the top right, one for each suit, from the ace up to"
    " the king. Cups and coins are red; swords and wands are black.",
    "In the columns, cards go down by one in turns of red and black: a black six on a red"
    " seven. A run of them moves together.",
    "Tap a card and it goes where it can: home, onto a column, or into a cell. Or drag it"
    " where you want it.",
    KLONDIKE_HELP,
    FREECELL_HELP,
    "Every deal can be won. Undo goes back as far as you like, and Restart puts the cards back"
    " as they were dealt. Hint lights a useful move, though not always the best one. When only"
    " tidying up is left, Finish does it.",
    "Your level opens new card backs. Tap Cards to change them.",
)
"""How to play, on the phone."""

SPEC: GameSpec[Reading] = GameSpec(
    key="fortuneteller",
    name="The Fortune Teller",
    make=make,
    draw=draw_game,
    icon="🃏",
    timed=True,
    ready="",
    variants=VARIANTS,
    counter="MOVES",
    shown=moves,
    status_caption="HOME",
    status=cards_home,
    over_banner=False,
    banner_at=layout_for(7, 0).banner_at,
    says=says,
    controls=CONTROLS,
    keys=KEYS,
    drags=True,
    touch_help=TOUCH_HELP,
    taps=True,
    new_label="New deal",
    look=look,
)
"""The table laid out wide, Klondike turning one card first."""
PHONE: GameSpec[Reading] = replace(
    SPEC, make=make_upright, banner_at=layout_for(7, 0, upright=True).banner_at
)
"""The same, upright, to fill a phone held the usual way."""
