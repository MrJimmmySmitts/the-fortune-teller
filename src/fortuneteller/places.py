"""Where cards lie: the :class:`Place` of a pile, every pile on the :class:`Table`, and a move.

A table is never changed: a move makes a new one, so undoing it is going back to the old.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from typing import NamedTuple

from cardkit.cards import Suit
from cardkit.piles import Pile


class Kind(Enum):
    """The kinds of pile."""

    STOCK = "stock"  # face down, to turn cards from
    WASTE = "waste"  # the cards turned
    HOME = "home"  # a suit, built up from its ace
    CELL = "cell"  # room for one card
    COLUMN = "column"  # building down, in turns of red and black


class Place(NamedTuple):
    """Where a pile is: its kind, and which of them it is, from the left."""

    kind: Kind
    number: int = 0


STOCK = Place(Kind.STOCK)
WASTE = Place(Kind.WASTE)
SUITS = (Suit.HEARTS, Suit.SPADES, Suit.DIAMONDS, Suit.CLUBS)
"""The suits in the order their homes stand in."""


def home_of(suit: Suit) -> Place:
    """Return the home ``suit`` is built on."""
    return Place(Kind.HOME, SUITS.index(suit))


class Move(NamedTuple):
    """The top ``size`` cards of one pile onto another."""

    source: Place
    size: int
    to: Place


TURN = Move(STOCK, 0, WASTE)
"""Turning cards from the stock (or, once it's empty, the waste back into it)."""


@dataclass(frozen=True)
class Table:
    """Every pile, by its place."""

    piles: Mapping[Place, Pile]

    def __getitem__(self, place: Place) -> Pile:
        """Return the pile at ``place`` (an empty one, if there's no such pile)."""
        return self.piles.get(place, EMPTY)

    def __hash__(self) -> int:
        """Return a hash of what lies where."""
        return hash(frozenset(self.piles.items()))

    def places(self, kind: Kind) -> list[Place]:
        """Return the places of ``kind``, from the left."""
        return [place for place in self.piles if place.kind is kind]

    def put(self, changed: Mapping[Place, Pile]) -> Table:
        """Return it with the ``changed`` piles in place of their old ones."""
        return Table({**self.piles, **changed})

    @property
    def home(self) -> int:
        """Return how many cards are home."""
        return sum(len(self[place]) for place in self.places(Kind.HOME))


EMPTY = Pile()
