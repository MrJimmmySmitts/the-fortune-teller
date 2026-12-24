"""What both solitaires share: :class:`Rules`, over a :class:`~fortuneteller.places.Table`.

Homes are built up in suit from the ace, columns down in turns of red and black, and the
game's won with every card home. Klondike (:mod:`fortuneteller.klondike`) and FreeCell
(:mod:`fortuneteller.freecell`) say how it's dealt, which runs lift and what an empty
column takes.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence

from cardkit.cards import Card
from cardkit.piles import Pile
from cardkit.runs import alternates, next_in_suit, run_length

from fortuneteller.places import SUITS, TURN, Kind, Move, Place, Table, home_of

CARDS = 52


class Rules(ABC):
    """One solitaire's rules."""

    columns: int
    cells: int = 0

    @abstractmethod
    def deal(self, cards: Sequence[Card]) -> Table:
        """Lay ``cards`` (a shuffled deck) out."""

    @abstractmethod
    def lifts(self, table: Table, count: int, to: Place) -> bool:
        """Return whether a run of ``count`` can be moved to ``to`` at once."""

    @abstractmethod
    def fills(self, card: Card) -> bool:
        """Return whether ``card`` may go (at the head of its run) on an empty column."""

    def turned(self, table: Table) -> Table | None:
        """Return the table with the stock turned (``None``: there's nothing to turn)."""
        del table
        return None

    # ----- moves -----

    def run(self, table: Table, place: Place) -> int:
        """Return how many cards can be picked up together from the top of ``place``."""
        pile = table[place]
        if place.kind is Kind.COLUMN:
            return run_length(pile.up)
        return 1 if pile and place.kind is not Kind.STOCK else 0

    def allows(self, table: Table, move: Move) -> bool:
        """Return whether ``move`` can be made."""
        if move == TURN:
            return self.turned(table) is not None
        source, count, to = move
        if source == to or not 1 <= count <= self.run(table, source):
            return False
        card = table[source].last(count)[0]
        under = table[to].top
        if to.kind is Kind.HOME:
            return count == 1 and to == home_of(card.suit) and next_in_suit(under, card)
        if to.kind is Kind.CELL:
            return count == 1 and to.number < self.cells and under is None
        if to.kind is not Kind.COLUMN or not self.lifts(table, count, to):
            return False
        return self.fills(card) if under is None else alternates(under, card)

    def made(self, table: Table, move: Move) -> Table:
        """Return the table once ``move`` (an allowed one) is made, what it uncovers face up."""
        if move == TURN:
            return self.turned(table) or table
        source, count, to = move
        cards = table[source].last(count)
        left = table[source].without(count)
        if source.kind is Kind.COLUMN:
            left = left.turned_up()
        return table.put({source: left, to: table[to].with_cards(cards)})

    def moves(self, table: Table) -> list[Move]:
        """Return every move of cards there is (not turning the stock, nor pointless ones).

        Pointless: a whole column to an empty one, a card from one cell to another, or a
        card back from home (allowed, but only the player knows why they'd want it).
        """
        places = [place for place in table.piles if place.kind is not Kind.STOCK]
        found = []
        for source in places:
            if source.kind is Kind.HOME:
                continue
            for count in range(1, self.run(table, source) + 1):
                whole = count == len(table[source])
                for to in places:
                    shuffling = not table[to] and to.kind is source.kind and whole
                    move = Move(source, count, to)
                    if not shuffling and self.allows(table, move):
                        found.append(move)
        return found

    def won(self, table: Table) -> bool:
        """Return whether every card is home."""
        return table.home == CARDS

    def homeward(self, table: Table) -> Move | None:
        """Return a move that takes a card home (``None``: none can go now)."""
        for source in table.piles:
            card = table[source].top
            if card is None or source.kind in {Kind.HOME, Kind.STOCK}:
                continue
            move = Move(source, 1, home_of(card.suit))
            if self.allows(table, move):
                return move
        return None


def bare(columns: Sequence[Pile], cells: int = 0) -> dict[Place, Pile]:
    """Return ``columns`` in their places, with empty homes (and ``cells``) for a deal."""
    piles = {Place(Kind.CELL, index): Pile() for index in range(cells)}
    piles |= {Place(Kind.HOME, index): Pile() for index in range(len(SUITS))}
    piles |= {Place(Kind.COLUMN, index): pile for index, pile in enumerate(columns)}
    return piles
