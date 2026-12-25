"""A solver for Klondike, in plain numbers for speed.

A card is ``(rank - 1) * 4 + suit``, the suit its home's place, so even suits are red. A
state is (columns, homes, talon, turned): each column (its cards, how many face down),
each home how many cards it has, the talon the waste then the stock in the order it turns,
and how many of those are turned.
"""

from cardkit.solitaire import STOCK, TURN, WASTE, Move
from cardkit.table import Spot

from fortuneteller.games import SUITS

from winnable.search import search

COLUMN = [Spot("column", n) for n in range(7)]
HOME = [Spot("home", n) for n in range(4)]


def number(card):
    """Return ``card`` as a number."""
    return (card.rank - 1) * 4 + SUITS.index(card.suit)


def goes(under, card):
    """Return whether ``card`` goes on ``under`` in a column."""
    return (under >> 2) == (card >> 2) + 1 and (under ^ card) & 1


def safe(card, homes):
    """Return whether ``card`` can go home with nothing lost: nothing left needs it below."""
    rank, other = card >> 2, 1 - (card & 1)
    return rank < 2 or min(homes[other], homes[other + 2]) >= rank


def start(table):
    """Return the state of a dealt ``table``."""
    columns = tuple(
        (tuple(number(card) for card in table[place].cards), table[place].down) for place in COLUMN
    )
    talon = tuple(number(card) for card in table[STOCK].cards[::-1])
    return columns, (0, 0, 0, 0), talon, 0


def key(state):
    """Return ``state`` without which column is which."""
    columns, homes, talon, turned = state
    return tuple(sorted(columns)), homes, talon, turned


def won(state):
    """Return whether it's as good as won: nothing face down, and nothing left to turn."""
    return sum(state[1]) == 52


def worth(state):
    """Return how far from won it looks."""
    columns, homes, talon, _turned = state
    down = sum(down for _cards, down in columns)
    return 6 * down + 2 * (52 - sum(homes)) + len(talon)


def turns(talon, turned, draw):
    """Yield (turns made, cards turned) for each card the talon can show."""
    seen, made = set(), 0
    while turned not in seen:
        seen.add(turned)
        if turned:
            yield made, turned
        turned = 0 if turned >= len(talon) else min(turned + draw, len(talon))
        made += 1
        if not talon:
            return


def _homed(homes, card):
    suit = card & 3
    return homes[:suit] + (homes[suit] + 1,) + homes[suit + 1 :]


def _with(columns, changes):
    new = list(columns)
    for index, column in changes:
        new[index] = column
    return tuple(new)


def _left(column, count):
    cards, down = column
    cards = cards[: len(cards) - count]
    return cards, min(down, max(len(cards) - 1, 0))


def steps(draw):
    """Return the solver's steps for a game turning ``draw`` at a time."""

    def each(state):
        columns, homes, talon, turned = state
        found = []
        for index, column in enumerate(columns):
            cards, down = column
            if not cards:
                continue
            card = cards[-1]
            if homes[card & 3] == card >> 2:
                move = (Move(COLUMN[index], 1, HOME[card & 3]),)
                after = (_with(columns, [(index, _left(column, 1))]), _homed(homes, card), talon,
                         turned)  # fmt: skip
                if safe(card, homes):
                    return [(move, after)]
                found.append((move, after))
        empty = next((n for n, (cards, _down) in enumerate(columns) if not cards), None)
        tops = [(n, cards[-1]) for n, (cards, _down) in enumerate(columns) if cards]
        for index, column in enumerate(columns):
            cards, down = column
            for at in range(down, len(cards)):
                card = cards[at]
                count = len(cards) - at
                if at > down:  # part of a run: only to free a card that can go home
                    freed = cards[at - 1]
                    if homes[freed & 3] != freed >> 2:
                        continue
                targets = [n for n, top in tops if n != index and goes(top, card)]
                if card >> 2 == 12 and at and empty is not None:
                    targets.append(empty)
                for to in targets:
                    there, hid = columns[to]
                    moved = _with(columns, [(index, _left(column, count)),
                                            (to, (there + cards[at:], hid))])  # fmt: skip
                    move = (Move(COLUMN[index], count, COLUMN[to]),)
                    found.append((move, (moved, homes, talon, turned)))
        for made, shown in turns(talon, turned, draw):
            card = talon[shown - 1]
            left = talon[: shown - 1] + talon[shown:]
            turning = (TURN,) * made
            if homes[card & 3] == card >> 2:
                move = (*turning, Move(WASTE, 1, HOME[card & 3]))
                found.append((move, (columns, _homed(homes, card), left, shown - 1)))
            targets = [n for n, top in tops if goes(top, card)]
            if card >> 2 == 12 and empty is not None:
                targets.append(empty)
            for to in targets:
                there, hid = columns[to]
                moved = _with(columns, [(to, ((*there, card), hid))])
                move = (*turning, Move(WASTE, 1, COLUMN[to]))
                found.append((move, (moved, homes, left, shown - 1)))
        for suit, height in enumerate(homes):
            card = (height - 1) * 4 + suit
            if height < 3:
                continue
            for to, top in tops:
                if goes(top, card):
                    there, hid = columns[to]
                    lower = homes[:suit] + (height - 1,) + homes[suit + 1 :]
                    moved = _with(columns, [(to, ((*there, card), hid))])
                    found.append(
                        ((Move(HOME[suit], 1, COLUMN[to]),), (moved, lower, talon, turned))
                    )
        return found

    return each


def solve(table, draw, most=20000):
    """Return moves that win ``table`` (``None``: none found)."""
    return search(start(table), key, worth, steps(draw), won, most)
