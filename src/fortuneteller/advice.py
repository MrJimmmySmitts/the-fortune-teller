"""What's worth doing on a table: a hint, where a tapped card goes, and the end in sight.

Advice sees only what the player does (a card face down is never looked at), so a hint is
a useful move, not a promise that it's the winning one.
"""

from __future__ import annotations

from fortuneteller.places import TURN, WASTE, Kind, Move, Place, Table
from fortuneteller.rules import CARDS, Rules

USELESS = 0
"""The worth of a move that gets the player nowhere."""


def _worth(rules: Rules, table: Table, move: Move) -> int:
    """Return how useful ``move`` looks (:data:`USELESS`: it isn't)."""
    source, count, to = move
    pile = table[source]
    left = len(pile) - count
    if to.kind is Kind.HOME:
        return 90 if pile.down and left == pile.down else 80
    if source.kind is Kind.COLUMN and pile.down and left == pile.down:
        return 70 + min(pile.down, 9)  # it turns a card up, the deepest column first
    if source.kind is Kind.WASTE:
        return 50
    if source.kind is Kind.CELL and to.kind is Kind.COLUMN:
        return 60 if table[to] else 20
    if to.kind is Kind.COLUMN and table[to] and count == rules.run(table, source):
        # A whole run onto a longer one: worth it if it empties a column or frees a new card.
        return 45 if not left or pile.cards[left - 1].rank != pile.cards[left].rank + 1 else 30
    if rules.cells and to.kind is Kind.CELL:
        return 10
    if rules.cells and to.kind is Kind.COLUMN and not table[to]:
        return 15
    return USELESS


def hint(rules: Rules, table: Table) -> Move | None:
    """Return a move worth making, or turning the stock if that leads to one (or ``None``)."""
    best = max(rules.moves(table), key=lambda move: _worth(rules, table, move), default=None)
    if best is not None and _worth(rules, table, best) > USELESS:
        return best
    return TURN if _in_the_stock(rules, table) else None


def _in_the_stock(rules: Rules, table: Table) -> bool:
    """Return whether turning the stock, right round if need be, shows a card that can move."""
    seen: set[Table] = set()
    now = rules.turned(table)
    while now is not None and now not in seen:
        seen.add(now)
        if any(move.source == WASTE for move in rules.moves(now)):
            return True
        now = rules.turned(now)
    return False


def stuck(rules: Rules, table: Table) -> bool:
    """Return whether no card can move, now or by turning the stock (a card home aside)."""
    return not rules.moves(table) and not _in_the_stock(rules, table)


def best_place(rules: Rules, table: Table, source: Place, count: int) -> Move | None:
    """Return where ``count`` cards tapped at ``source`` go: home, a column, or a cell.

    A run that can't go whole isn't split. Of columns, one with cards comes before an empty
    one (a king alone at the top of its column stays put).
    """
    pile = table[source]
    order = (Kind.HOME, Kind.COLUMN, Kind.CELL)
    found = []
    for to in table.piles:
        move = Move(source, count, to)
        if to.kind not in order or (source.kind is Kind.CELL and to.kind is Kind.CELL):
            continue
        whole = count == len(pile)
        if source.kind is Kind.COLUMN and to.kind is Kind.COLUMN and whole and not table[to]:
            continue
        if rules.allows(table, move):
            found.append((order.index(to.kind), not table[to], move))
    return min(found, key=lambda each: each[:2])[2] if found else None


def ending(rules: Rules, table: Table) -> list[Move] | None:
    """Return the moves that take every card home from here, one after another, or ``None``.

    Only once nothing's face down in the columns, and only by moves home and turning the
    stock: when it can be done, the rest of the game is no more than tidying up.
    """
    if any(table[place].down for place in table.places(Kind.COLUMN)):
        return None
    moves: list[Move] = []
    turns = 0
    while table.home < CARDS:
        move = rules.homeward(table)
        turns = 0 if move is not None else turns + 1
        if move is None:
            left = sum(len(table[place]) for place in table.piles if place.kind is Kind.STOCK)
            if turns > left + len(table[WASTE]) + 2 or rules.turned(table) is None:
                return None
            move = TURN
        moves.append(move)
        table = rules.made(table, move)
    return moves
