"""A solver for FreeCell, in plain numbers for speed (cards as in the Klondike solver's).

A state is (columns, cells, homes). Cells and columns are kept in their places for the
moves, and the search tells states apart without them.
"""

from cardkit.solitaire import Move
from cardkit.table import Spot

from fortuneteller.games import SUITS

from winnable.klondike import goes, number, safe
from winnable.search import search

COLUMN = [Spot("column", n) for n in range(8)]
CELL = [Spot("cell", n) for n in range(4)]
HOME = [Spot("home", n) for n in range(4)]


def start(table):
    """Return the state of a dealt ``table``."""
    columns = tuple(tuple(number(card) for card in table[place].cards) for place in COLUMN)
    return columns, (None,) * 4, (0, 0, 0, 0)


def key(state):
    """Return ``state`` without which column or cell is which."""
    columns, cells, homes = state
    return tuple(sorted(columns)), frozenset(cells), homes


def won(state):
    """Return whether every card is home."""
    return sum(state[2]) == 52


def worth(state):
    """Return how far from won it looks: cards not home, in the way, or out of order."""
    columns, cells, homes = state
    total = 3 * (52 - sum(homes)) + 3 * sum(card is not None for card in cells)
    for cards in columns:
        if not cards:
            total -= 3
        for at, card in enumerate(cards):
            above = len(cards) - at - 1
            if homes[card & 3] == card >> 2:
                total += 2 * above
            if at and not goes(cards[at - 1], card):
                total += 1
    return total


def _change(items, index, item):
    return (*items[:index], item, *items[index + 1 :])


def steps(state):
    """Return each (moves, state after)."""
    columns, cells, homes = state
    found = []
    tops = [(COLUMN[n], n, cards[-1]) for n, cards in enumerate(columns) if cards]
    held = [(CELL[n], n, card) for n, card in enumerate(cells) if card is not None]
    for place, n, card in tops + held:
        if homes[card & 3] != card >> 2:
            continue
        up = _change(homes, card & 3, homes[card & 3] + 1)
        if place.kind == "column":
            after = (_change(columns, n, columns[n][:-1]), cells, up)
        else:
            after = (columns, _change(cells, n, None), up)
        move = (Move(place, 1, HOME[card & 3]),)
        if safe(card, homes):
            return [(move, after)]
        found.append((move, after))
    free = next((n for n, card in enumerate(cells) if card is None), None)
    frees = sum(card is None for card in cells)
    empties = [n for n, cards in enumerate(columns) if not cards]
    for place, n, card in held:
        targets = [to for _place, to, top in tops if goes(top, card)] + empties[:1]
        for to in targets:
            after = (_change(columns, to, (*columns[to], card)), _change(cells, n, None), homes)
            found.append(((Move(place, 1, COLUMN[to]),), after))
    for place, n, card in tops:
        cards = columns[n]
        run = 1
        while run < len(cards) and goes(cards[-run - 1], cards[-run]):
            run += 1
        for to_place, to, top in tops:
            count = (top >> 2) - (card >> 2)
            if to == n or not 1 <= count <= min(run, (frees + 1) << len(empties)):
                continue
            if goes(top, cards[-count]):
                moved = _change(columns, n, cards[:-count])
                moved = _change(moved, to, columns[to] + cards[-count:])
                found.append(((Move(place, count, to_place),), (moved, cells, homes)))
        if empties:
            most = min(run, (frees + 1) << (len(empties) - 1))
            for count in {1, most}:
                if count < len(cards):
                    moved = _change(columns, n, cards[:-count])
                    moved = _change(moved, empties[0], cards[-count:])
                    found.append(
                        ((Move(place, count, COLUMN[empties[0]]),), (moved, cells, homes))
                    )
        if free is not None:
            after = (_change(columns, n, cards[:-1]), _change(cells, free, card), homes)
            found.append(((Move(place, 1, CELL[free]),), after))
    return found


def solve(table, most=15000):
    """Return moves that win ``table`` (``None``: none found)."""
    return search(start(table), key, worth, steps, won, most)
