"""The solitaires at the table, described: Klondike, turning one or three, FreeCell and Yukon.

The lists of deals are in ``data/``: only ones that have been won. A change to what a solitaire
is here makes its list wrong (``task deals`` finds another).
"""

from __future__ import annotations

from functools import partial

from cardkit.advice import CELLS, USUAL, Advice
from cardkit.cards import KING, Suit
from cardkit.game import Setup
from cardkit.placing import Builds, Closed, Holds, Lifts, LiftsRun, OneByOne, Starts
from cardkit.proven import Proven
from cardkit.runs import alternates
from cardkit.solitaire import Dealt, Kind, Solitaire, Stock, homes

SUITS = (Suit.HEARTS, Suit.SPADES, Suit.DIAMONDS, Suit.CLUBS)
"""The suits in the order their homes stand in."""


def _klondike(draw: int) -> Solitaire:
    """Return Klondike, turning ``draw`` cards at a time."""
    column = (Builds(alternates), Starts(KING), LiftsRun(alternates))
    return Solitaire(
        kinds=(
            Kind("stock", rules=(Closed(), Lifts(0))),
            Kind("waste", rules=(Closed(), Lifts(1))),
            homes(SUITS),
            Kind("column", 7, column, turns_up=True),
        ),
        dealt=Dealt("column", up=(1,) * 7, down=range(7)),
        stock=Stock(draw),
    )


KLONDIKE = _klondike(1)
KLONDIKE_THREE = _klondike(3)
FREECELL = Solitaire(
    kinds=(
        Kind("cell", 4, rules=(Holds(1), Lifts(1))),
        homes(SUITS),
        Kind("column", 8, rules=(Builds(alternates), OneByOne(), LiftsRun(alternates))),
    ),
    dealt=Dealt("column", up=(7,) * 4 + (6,) * 4, across=True),
)
YUKON = Solitaire(
    kinds=(homes(SUITS), Kind("column", 7, (Builds(alternates), Starts(KING)), turns_up=True)),
    dealt=Dealt("column", up=(1,) + (5,) * 6, down=range(7)),
)

STAIRCASE = ("stock waste . " + "home " * 4, "column " * 7)
CELLS_ABOVE = ("cell " * 4 + "home " * 4, "column " * 8)
HOMES_ABOVE = (". . . " + "home " * 4, "column " * 7)
_deals = partial(partial, Proven.shipped, "fortuneteller.data")

GAMES = {
    "klondike": Setup(KLONDIKE, STAIRCASE, _deals("klondike.txt")),
    "klondike3": Setup(KLONDIKE_THREE, STAIRCASE, _deals("klondike3.txt")),
    "freecell": Setup(FREECELL, CELLS_ABOVE, _deals("freecell.txt"), Advice((*USUAL, *CELLS))),
    "yukon": Setup(YUKON, HOMES_ABOVE, _deals("yukon.txt"), widest=12),  # (long columns)
}
"""Each, ready to play, by its key."""
VARIANTS = (("klondike", "Klondike 1"), ("klondike3", "Klondike 3"), ("freecell", "FreeCell"),
            ("yukon", "Yukon"))  # fmt: skip
"""Each one's key and name, in the order they're offered."""


def known(variant: str) -> str:
    """Return ``variant`` if there's such a game, else the first."""
    return variant if variant in GAMES else VARIANTS[0][0]
