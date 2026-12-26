"""Tables laid out by hand, for the tests and scenes: cards written ``QH``, ``10S`` and so on."""

from __future__ import annotations

import sys
from pathlib import Path

from arcadekit.vector import Vec
from cardkit.advice import ending, stuck
from cardkit.cards import LETTERS, Card, Suit
from cardkit.piles import Pile
from cardkit.solitaire import STOCK, WASTE, Move
from cardkit.table import Spot, Table

from fortuneteller.games import SUITS
from fortuneteller.reading import Reading

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import winnable_deals

RANKS = {letter: rank for rank, letter in LETTERS.items()}
BY_LETTER = {suit.value[0].upper(): suit for suit in Suit}


def card(name: str) -> Card:
    """Return the card written ``name``, such as ``QH``, the queen of hearts."""
    rank = name[:-1]
    return Card(RANKS.get(rank) or int(rank), BY_LETTER[name[-1]])


def pile(names: str = "", down: int = 0) -> Pile:
    """Return the cards ``names``, bottom up, the first ``down`` face down."""
    return Pile(tuple(card(name) for name in names.split()), down)


def column(index: int) -> Spot:
    """Return a column's spot."""
    return Spot("column", index)


def cell(index: int) -> Spot:
    """Return a cell's spot."""
    return Spot("cell", index)


def home_of(suit: Suit | None) -> Spot:
    """Return the home ``suit`` is built on."""
    return Spot("home", SUITS.index(suit))


def homes(**heights: int) -> dict[Spot, Pile]:
    """Return the homes, each suit named built as high as it says."""
    built = {}
    for suit in SUITS:
        height = heights.get(suit.value, 0)
        built[home_of(suit)] = Pile(tuple(Card(rank, suit) for rank in range(1, height + 1)))
    return built


def laid(game: Reading, piles: dict[Spot, Pile]) -> Reading:
    """Return ``game`` with only ``piles`` on the table, and what can be done worked out."""
    top, solitaire = game.top, game.top.play.solitaire
    top.play.now = Table({**{spot: Pile() for spot in top.table.piles}, **piles})
    top.ending, top.stuck = ending(solitaire, top.table), stuck(solitaire, top.table)
    game.redraw()
    game.score = game.home
    return game


def push(game: Reading, key: str) -> None:
    """Tap the button named ``key``: ``undo``, ``hint``, ``restart`` or ``cards``."""
    game.point(*game.page.box_of(key, game.frame.whole).centre)


def run(game: Reading, seconds: float) -> None:
    """Play ``game`` on for ``seconds``."""
    for _ in range(round(seconds * 120)):
        game.step()


# ----- for the scenes -----


def spots(game: Reading) -> dict[Spot, Vec]:
    """Return where each pile is."""
    return game.top.layout.spots


def corners(game: Reading, spot: Spot) -> list[Vec]:
    """Return the top left corner of each card at ``spot``."""
    return game.top.layout.corners(game.top.table, spot)


def possible(game: Reading) -> list[tuple[Spot, int, Spot]]:
    """Return the moves of cards there are."""
    moves = game.top.play.solitaire.moves(game.top.table)
    return [(move.source, move.size, move.to) for move in moves]


def solution(game: Reading) -> list[tuple[Spot, int, Spot]]:
    """Return moves that win ``game`` from its deal, turning the stock among them."""
    found = winnable_deals.solution(game.variant, game.deal)
    assert found is not None
    return [(move.source, move.size, move.to) if isinstance(move, Move) else (STOCK, 0, WASTE)
            for move in found]  # fmt: skip


def taps_there(game: Reading, move: tuple[Spot, int, Spot]) -> bool:
    """Return whether a tap on ``move``'s cards sends them there."""
    top, (source, size, to) = game.top, move
    best = top.advice.best_place(top.play.solitaire, top.table, source, size)
    return source.kind != "home" and best is not None and best.to == to


def state(game: Reading) -> str:
    """Return all that's going on, as a player would meet it."""
    top = game.top
    held = top.carried and (*top.carried.what, top.carried.held)
    lit = [sorted((str(what), why.value) for what, why in each.items()) for each in top.lit()]
    left: object = top.ending and [
        (move.source, move.size, move.to) if isinstance(move, Move) else "turn"
        for move in top.ending
    ]
    where = {card: (round(at.x, 6), round(at.y, 6)) for card, at in top.where().items()}
    return repr((
        game.phase.name, game.won, game.ticks, game.score, game.deal, game.moves, top.play.moved,
        [(tuple(spot), pile.cards, pile.down) for spot, pile in top.table.piles.items()],
        held, lit, sorted(map(str, top.gliding)), left, top.finishing, top.stuck,
        game.look.key, where, game.note,
    ))  # fmt: skip
