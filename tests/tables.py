"""Tables laid out by hand, for the tests: cards written as ``QH``, ``10S`` and so on."""

from __future__ import annotations

from cardkit.cards import LETTERS, Card, Suit
from cardkit.piles import Pile

from fortuneteller.places import SUITS, Kind, Place, Table, home_of
from fortuneteller.reading import Reading

RANKS = {letter: rank for rank, letter in LETTERS.items()}
BY_LETTER = {suit.value[0].upper(): suit for suit in Suit}


def card(name: str) -> Card:
    """Return the card written ``name``, such as ``QH``, the queen of hearts."""
    rank = name[:-1]
    return Card(RANKS.get(rank) or int(rank), BY_LETTER[name[-1]])


def pile(names: str = "", down: int = 0) -> Pile:
    """Return the cards ``names``, bottom up, the first ``down`` face down."""
    return Pile(tuple(card(name) for name in names.split()), down)


def column(index: int) -> Place:
    """Return a column's place."""
    return Place(Kind.COLUMN, index)


def cell(index: int) -> Place:
    """Return a cell's place."""
    return Place(Kind.CELL, index)


def homes(**heights: int) -> dict[Place, Pile]:
    """Return the homes, each suit named built as high as it says."""
    built = {}
    for suit in SUITS:
        height = heights.get(suit.value, 0)
        built[home_of(suit)] = Pile(tuple(Card(rank, suit) for rank in range(1, height + 1)))
    return built


def laid(game: Reading, piles: dict[Place, Pile]) -> Reading:
    """Return ``game`` with only ``piles`` on the table, and what can be done worked out."""
    empty = {place: Pile() for place in game.table.piles}
    game.table = Table(empty)  # (so no card is missed from where it was)
    game._show(Table({**empty, **piles}))
    game.glides.clear()
    return game


def run(game: Reading, seconds: float) -> None:
    """Play ``game`` on for ``seconds``."""
    for _ in range(round(seconds * 120)):
        game.step()
