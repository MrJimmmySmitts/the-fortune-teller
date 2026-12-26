"""The game as arcadeshell's screens show it: :data:`SPEC` and :data:`PHONE` (no toolkit).

One :class:`~arcadeshell.spec.GameSpec` for the computer (the table wide, its buttons down
the side) and one for the phone (upright, the buttons along the bottom): alloengine's for a
solitaire, with the games to play and how to play them. An app that brings the game into its own
makes a copy with :func:`dataclasses.replace`.
"""

from __future__ import annotations

from dataclasses import replace

from alloengine.cards import card_spec
from arcadeshell.spec import GameSpec
from cardkit.frame import UPRIGHT

from fortuneteller.games import VARIANTS
from fortuneteller.reading import Reading
from fortuneteller.teller import Teller


def make(seed: int, variant: str, teller: Teller | None = None) -> Reading:
    """Return a new game of ``variant``, laid out wide."""
    return Reading(seed, variant, teller)


def make_upright(seed: int, variant: str, teller: Teller | None = None) -> Reading:
    """Return a new game of ``variant``, laid out upright for a phone."""
    return Reading(seed, variant, teller, upright=True)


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
YUKON_HELP = (
    "Yukon: there's no stock. Any face-up card moves with every card on it, in order or not, so"
    " only the card you pick has to fit. Only a king goes on an empty column."
)
TOUCH_HELP = (
    "Get every card home: four piles at the top right, one for each suit, from the ace up to"
    " the king. Hearts and diamonds are red; spades and clubs are black.",
    "In the columns, cards go down by one in turns of red and black: a black six on a red"
    " seven. A run of them moves together.",
    "Tap a card and it goes where it can: home, onto a column, or into a cell. Or drag it"
    " where you want it.",
    KLONDIKE_HELP,
    FREECELL_HELP,
    YUKON_HELP,
    "Every deal can be won. Undo goes back as far as you like, and Restart puts the cards back"
    " as they were dealt. Hint lights a useful move, though not always the best one. When only"
    " tidying up is left, Finish does it.",
    "Your level opens new card backs. Tap Cards to change them.",
)
"""How to play, on the phone."""

SPEC: GameSpec[Reading] = card_spec(
    "fortuneteller",
    "The Fortune Teller",
    make,
    icon="🃏",
    variants=VARIANTS,
    controls=CONTROLS,
    touch_help=TOUCH_HELP,
)
"""The table laid out wide, Klondike turning one card first."""
PHONE: GameSpec[Reading] = replace(SPEC, make=make_upright, banner_at=UPRIGHT.banner_at)
"""The same, upright, to fill a phone held the usual way."""
