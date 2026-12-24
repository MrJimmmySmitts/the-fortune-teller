"""FreeCell: every card face up in eight columns, and four cells to set one down in each.

Cards move one at a time by the rules; a run moves at once if there's the room (free cells
and empty columns) to have moved it one by one.
"""

from __future__ import annotations

from collections.abc import Sequence

from cardkit.cards import Card
from cardkit.piles import Pile

from fortuneteller.places import Kind, Place, Table
from fortuneteller.rules import Rules, bare

COLUMNS = 8
CELLS = 4


class FreeCell(Rules):
    """FreeCell."""

    columns = COLUMNS
    cells = CELLS

    def deal(self, cards: Sequence[Card]) -> Table:
        """Deal every card face up, along the columns in turn."""
        columns = [Pile(tuple(cards[index::COLUMNS])) for index in range(COLUMNS)]
        return Table(bare(columns, CELLS))

    def lifts(self, table: Table, count: int, to: Place) -> bool:
        """Return whether there's room to move ``count`` cards one by one."""
        return count <= room(table, to)

    def fills(self, card: Card) -> bool:
        """Any card starts an empty column."""
        del card
        return True


def room(table: Table, to: Place) -> int:
    """Return how many cards can move to ``to`` at once.

    It's one more than the free cells, doubled for each empty column on the way.
    """
    cells = sum(not table[place] for place in table.places(Kind.CELL))
    empty = sum(not table[place] for place in table.places(Kind.COLUMN) if place != to)
    return (cells + 1) << empty
