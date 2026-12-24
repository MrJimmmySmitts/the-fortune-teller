"""Klondike: seven columns, most of them face down, and a stock turned one or three at a time.

Any run lifts, only a king goes on an empty column, and the stock goes round as often as
the player likes.
"""

from __future__ import annotations

from collections.abc import Sequence

from cardkit.cards import KING, Card
from cardkit.piles import Pile

from fortuneteller.places import STOCK, WASTE, Place, Table
from fortuneteller.rules import Rules, bare

COLUMNS = 7


class Klondike(Rules):
    """Klondike, turning ``draw`` cards at a time."""

    columns = COLUMNS

    def __init__(self, draw: int) -> None:
        """Turn ``draw`` cards from the stock at a time."""
        self.draw = draw

    def deal(self, cards: Sequence[Card]) -> Table:
        """Deal one card to the first column, two to the next, and so on, the last face up."""
        columns, dealt = [], 0
        for index in range(COLUMNS):
            columns.append(Pile(tuple(cards[dealt : dealt + index + 1]), down=index))
            dealt += index + 1
        stock = tuple(cards[dealt:])
        return Table({STOCK: Pile(stock, len(stock)), WASTE: Pile(), **bare(columns)})

    def lifts(self, table: Table, count: int, to: Place) -> bool:
        """Any run lifts."""
        del table, count, to
        return True

    def fills(self, card: Card) -> bool:
        """Only a king starts an empty column."""
        return card.rank == KING

    def turned(self, table: Table) -> Table | None:
        """Turn the next cards onto the waste, or once there are none, the waste back over."""
        stock, waste = table[STOCK], table[WASTE]
        if stock:
            count = min(self.draw, len(stock))
            left = Pile(stock.cards[:-count], len(stock) - count)
            return table.put({STOCK: left, WASTE: waste.with_cards(stock.last(count)[::-1])})
        if not waste:
            return None
        return table.put({STOCK: Pile(waste.cards[::-1], len(waste)), WASTE: Pile()})
