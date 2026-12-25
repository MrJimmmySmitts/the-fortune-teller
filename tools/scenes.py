"""The scenes ``task record`` plays (see ``alloengine.recording``): readings of every sort.

Whole deals of each solitaire, wide and upright: won by a player who knows the way (by dragging,
by tapping, by the keys and Finish), and muddled through by one who doesn't, who taps, drags and
drops anywhere, and undoes, restarts and asks for hints as they go. Then each thing on its own:
every place tapped, every card dragged everywhere, the stock turned right round, a card gliding
and one refused, every hint's glow, every button, each card and back drawn, and the deals.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Callable, Iterator
from functools import partial
from pathlib import Path
from typing import cast

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))

from alloengine.recording import Look, Scene
from arcadekit.core import Control, Phase
from arcadekit.vector import Vec
from cardkit.cards import Card
from cardkit.piles import Pile
from sketches import Recorder
from sketchkit.sketch import Sketch
from tables import cell, column, homes, laid, pile

from fortuneteller.deals import deal_number, winnable
from fortuneteller.layout import Button
from fortuneteller.palette import LIGHT
from fortuneteller.places import STOCK, SUITS, TURN, WASTE, Kind, Move, Place, home_of
from fortuneteller.reading import Reading
from fortuneteller.spec import PHONE, SPEC, cards_home, look, moves, says
from fortuneteller.teller import BACKS, Teller
from fortuneteller.variants import FREECELL, KLONDIKE, KLONDIKE_THREE, RULES
from winnable import freecell, klondike

GAMES = tuple(RULES)
SHAPES = {"wide": False, "upright": True}
MASTER = Teller(12, "orrery")
LOOK_EVERY = 40  # steps


def state(game: Reading) -> str:
    """Return all that's going on, as a player would meet it."""
    return repr((
        game.phase.name, game.won, game.ticks, game.score, game.deal, game.moved, len(game.past),
        [(place, found.cards, found.down) for place, found in game.table.piles.items()],
        game.carried, game.hinted, game.no_hint, game.glides, game.finish, game.finishing,
        game.stuck, game.refused, game.changes, game.back.key, game.where(), says(game),
        moves(game), cards_home(game), look(game),
    ))  # fmt: skip


def seen(game: Reading, *, light: bool = False) -> Look:
    """Return what's drawn of ``game``."""
    sketch = Recorder()
    if light:
        sketch.colours = LIGHT
    SPEC.draw(cast(Sketch, sketch), game)
    return Look(repr(sketch.calls))


def shown(game: Reading) -> Iterator[str | Look]:
    """Yield ``game`` as it is, and as it's drawn, dark and light."""
    yield state(game)
    yield seen(game)
    yield seen(game, light=True)


def watched(game: Reading, steps: int) -> Iterator[str | Look]:
    """Let ``game`` go on for ``steps``."""
    for step in range(steps):
        was = game.changes
        game.step()
        if game.changes != was or game.glides or step % 6 == 0:
            yield state(game)
        if step % LOOK_EVERY == 5:
            yield seen(game, light=step % (2 * LOOK_EVERY) == 5)


def dealt(seed: int, variant: str, teller: Teller | None = None, *, upright: bool) -> Reading:
    """Return a new game, made as arcadeshell makes it."""
    return (PHONE if upright else SPEC).make(seed, variant, teller)


# ----- a player's hand -----


def at(game: Reading, place: Place, count: int = 1) -> tuple[float, float]:
    """Return a point on the card ``count`` from the top at ``place`` (or on the bare place)."""
    corners = game.layout.corners(game.table, place)
    corner = corners[-count] if len(corners) >= count >= 1 else game.layout.spots[place]
    return corner.x + 2, corner.y + 0.4


def push(game: Reading, button: Button) -> None:
    """Press ``button``."""
    game.point(*game.layout.buttons[button].middle)


def drag(game: Reading, move: Move, off: Vec = Vec(), stops: int = 3) -> Iterator[str | Look]:  # noqa: B008 - never changed
    """Drag ``move``'s cards there, ``off`` the mark by so much, and let them go."""
    source, count, to = move
    start, corners = at(game, source, count), game.layout.corners(game.table, to)
    end = (corners[-1] if corners else game.layout.spots[to]) + Vec(2, 0.4) + off
    game.grab(*start)
    yield state(game)
    for stop in range(1, stops + 1):
        part = stop / stops
        game.aim(start[0] + (end.x - start[0]) * part, start[1] + (end.y - start[1]) * part)
        yield from watched(game, 2)
        yield seen(game)
    game.drop(end.x, end.y)
    yield state(game)


# ----- whole readings -----


def solution(game: Reading) -> list[Move]:
    """Return moves that win ``game``, from its deal."""
    if game.variant == FREECELL:
        found = freecell.solve(game.table)
    else:
        found = klondike.solve(game.table, 1 if game.variant == KLONDIKE else 3)
    assert found is not None
    return found


def won(seed: int, variant: str, *, upright: bool, by: str) -> Iterator[str | Look]:
    """Win a deal by a known way: ``by`` dragging, tapping where that does, or the keys too."""
    game = dealt(seed, variant, MASTER if seed % 2 else None, upright=upright)
    yield from shown(game)
    for move in solution(game):
        if by == "keys" and game.finish:
            break
        if move == TURN:
            if by == "keys":
                game.press(Control.ACTION)
                game.release(Control.ACTION)
            else:
                game.point(*at(game, STOCK))
        elif by != "dragging" and _taps_there(game, move):
            home = move.to.kind is Kind.HOME
            game.point(*at(game, move.source, move.size), alt=by == "keys" and home)
            yield from watched(game, 40)  # (a tap on the same pile sooner is a double one)
        else:
            yield from drag(game, move, stops=2)
        yield from watched(game, 4)
    game.press(Control.BOOST)
    yield from watched(game, 900)
    assert game.won
    yield from shown(game)


def _taps_there(game: Reading, move: Move) -> bool:
    """Return whether a tap on ``move``'s cards sends them there."""
    trial = Reading(game.seed, game.variant, upright=game.layout.upright)
    trial.table = game.table
    trial.point(*at(trial, move.source, move.size))
    return trial.moved == 1 and trial.table == game.rules.made(game.table, move)


def muddled(seed: int, variant: str, *, upright: bool, turns: int = 160) -> Iterator[str | Look]:
    """Play without knowing the way: useful moves, wild drags, and every button and key."""
    chance = random.Random(seed)
    game = dealt(seed, variant, Teller(1 + seed % 13), upright=upright)
    yield from shown(game)
    for _ in range(turns):
        if game.over:
            break
        yield from _turn(game, chance)
        yield from watched(game, chance.choice((0, 3, 12, 60)))
    game.press(Control.BOOST)
    yield from watched(game, 400)
    yield from shown(game)


def _turn(game: Reading, chance: random.Random) -> Iterator[str | Look]:
    """Do one thing, anything at all."""
    picked = chance.random()
    possible = game.rules.moves(game.table)
    if picked < 0.35 and possible:
        yield from drag(game, chance.choice(possible), stops=chance.choice((1, 3)))
    elif picked < 0.5:
        game.point(*at(game, next(iter(game.layout.spots))))  # (the stock, or the first cell)
    elif picked < 0.7:
        x, y = chance.uniform(0, game.width), chance.uniform(0, game.height * 0.85)
        game.point(x, y, alt=chance.random() < 0.3)
    elif picked < 0.82:
        game.grab(chance.uniform(0, game.width), chance.uniform(0, game.height * 0.85))
        game.aim(chance.uniform(0, game.width), chance.uniform(0, game.height))
        yield from watched(game, 5)
        if chance.random() < 0.2:
            game.let_go()
        else:
            game.drop(chance.uniform(0, game.width), chance.uniform(0, game.height))
    elif picked < 0.97:
        control = chance.choice(list(Control))
        game.press(control)
        yield state(game)
        game.release(control)
    else:
        push(game, chance.choice(list(Button)))
    yield state(game)


def round_the_stock(variant: str) -> Iterator[str | Look]:
    """Turn the stock right round twice, a card at a time or three, and undo half of it."""
    game = dealt(4, variant, upright=False)
    for turn in range(56):
        game.point(*at(game, STOCK))
        yield state(game)
        yield from watched(game, turn % 5 * 6)
        yield seen(game)
    for _ in range(28):
        push(game, Button.UNDO)
        yield from watched(game, 6)
    yield from shown(game)


# ----- one thing at a time -----


def tapped(variant: str, *, upright: bool) -> Iterator[str | Look]:
    """Tap all over the table, each on a game a little way in: both buttons, a grid of points."""
    for alt in (False, True):
        for across in range(24):
            for down in range(16):
                game = _begun(variant, upright=upright)
                game.point(game.width * (across + 0.5) / 24, game.height * (down + 0.5) / 16,
                           alt=alt)  # fmt: skip
                yield state(game)


def _begun(variant: str, *, upright: bool) -> Reading:
    """Return a game with every kind of place filled: cells, homes, a waste, a bare column."""
    game = dealt(2, variant, Teller(4, "sun"), upright=upright)
    piles = {
        **homes(hearts=2, spades=3), column(0): pile("5C 9H 8S 7H", 2), column(1): pile("8C"),
        column(3): pile("4H 10D 9S", 1), column(4): pile("3H"), column(5): pile("KC QD JS 10H"),
        column(6): pile("6D 4S"),
    }  # fmt: skip
    if variant == FREECELL:
        piles |= {cell(0): pile("AC"), cell(2): pile("KD"), column(7): pile("JH")}
    else:
        piles |= {STOCK: pile("2C AD JD", 3), WASTE: pile("KH QS 9D 3C 6S")}
    return laid(game, piles)


def dragged(variant: str, *, upright: bool) -> Iterator[str | Look]:
    """Drag from every place to every other, dead on and only partly over it."""
    places = list(_begun(variant, upright=upright).layout.spots)
    for source in places:
        for to in places:
            for count, off in ((1, Vec()), (1, Vec(7.5, 3)), (2, Vec(-5, -6)), (4, Vec(0, 9))):
                game = _begun(variant, upright=upright)
                yield from drag(game, Move(source, count, to), off, stops=1)
                yield from watched(game, 9)


def glided() -> Iterator[str | Look]:
    """Watch a card glide, a hint and a refusal fade, and a drag let go: every step of each."""
    for tap in (column(0), column(6), WASTE, STOCK):
        game = _begun(KLONDIKE, upright=False)
        game.point(*at(game, tap))
        yield from _each_step(game, 60)
    for act in (Reading.ask_hint, Reading.finish_up, Reading.change_back):
        game = _begun(KLONDIKE, upright=False)
        act(game)
        yield from _each_step(game, 310)
    game = _begun(KLONDIKE, upright=False)
    game.grab(*at(game, column(5), 3))
    game.aim(20, 90)
    yield from _each_step(game, 5)
    game.let_go()
    yield from _each_step(game, 30)


def _each_step(game: Reading, steps: int) -> Iterator[str | Look]:
    for _ in range(steps):
        yield state(game)
        yield seen(game)
        game.step()


def double_clicked() -> Iterator[str | Look]:
    """Tap a pile twice, further and further apart: one tap, then two."""
    for apart in range(30, 42):
        game = laid(Reading(1), {column(0): pile("3H 2H AH"), column(1): pile("9C")})
        for _ in range(3):
            game.point(*at(game, column(0)))
            yield from watched(game, apart)
        yield state(game)


def buttoned(level: int) -> Iterator[str | Look]:
    """Press every button, before a move, after one, and with Finish on offer."""
    kept: list[str] = []
    for prepare in _STATES:
        for button in Button:
            game = prepare(Teller(level, "moon", kept.append))
            for _ in range(3):
                push(game, button)
                yield repr(kept)
                yield from shown(game)
                yield from watched(game, 20)


def _moved(teller: Teller) -> Reading:
    game = Reading(3, KLONDIKE, teller)
    game.point(*at(game, STOCK))
    return game


def _nearly(teller: Teller) -> Reading:
    left = {column(0): pile("KC QC JC"), column(1): pile("KD")}
    return laid(Reading(3, KLONDIKE, teller), {**homes(hearts=13, spades=13, diamonds=12, clubs=10),
                                               **left})  # fmt: skip


_STATES: tuple[Callable[[Teller], Reading], ...] = (
    partial(Reading, 3, KLONDIKE), _moved, _nearly, partial(Reading, 3, FREECELL, upright=True),
)  # fmt: skip


def hinted() -> Iterator[str | Look]:
    """Ask for a hint on table after table: a move of every worth, the stock, none, and stuck."""
    tables: list[tuple[str, dict[Place, Pile]]] = [
        (KLONDIKE, {column(0): pile("5C AH", 1), column(1): pile("9C 8H", 1), column(2): pile("9S")}),
        (KLONDIKE, {column(1): pile("9C 8H", 1), column(2): pile("9S")}),
        (KLONDIKE, {WASTE: pile("8H"), column(2): pile("9S")}),
        (KLONDIKE, {column(0): pile("8H"), column(2): pile("9S")}),
        (KLONDIKE, {column(0): pile("9C 8H"), column(2): pile("9S"), STOCK: pile("4C", 1)}),
        (KLONDIKE, {column(0): pile("9S"), STOCK: pile("2C 8H 4D", 3)}),
        (KLONDIKE_THREE, {column(0): pile("9S"), STOCK: pile("2C 8H 4D", 3)}),
        (KLONDIKE_THREE, {column(0): pile("9S"), STOCK: pile("8H 2C 4D", 3)}),
        (KLONDIKE, {column(0): pile("8S"), STOCK: pile("4H", 1)}),
        (KLONDIKE, {column(0): pile("KH QS"), WASTE: pile("KD")}),
        (FREECELL, {cell(0): pile("8H"), column(0): pile("9S")}),
        (FREECELL, {cell(0): pile("8H")}),
        (FREECELL, {cell(0): pile("2H"), column(0): pile("KC 8D"), column(1): pile("9S")}),
        (FREECELL, {column(n): pile(f"5C {n + 2}H 9D") for n in range(8)}),
        (FREECELL, {**{cell(n): pile(f"{n + 5}D") for n in range(4)},
                    **{column(n): pile(f"{n + 3}H") for n in range(8)}}),
    ]  # fmt: skip
    for variant, piles in tables:
        for upright in (False, True):
            game = laid(Reading(1, variant, upright=upright), piles)
            yield from shown(game)
            game.press(Control.USE)
            yield from shown(game)
            yield from watched(game, 320)


def roomy() -> Iterator[str | Look]:
    """Move runs of every length in FreeCell with every number of cells and columns free."""
    run = "KC QD JS 10H 9C 8D 7S 6H 5C 4D 3S"
    for cells in range(5):
        for empty in range(3):
            for count in range(1, 11):
                for to in (column(1), column(7)):
                    piles = {cell(n): pile(f"{n + 2}C") for n in range(cells)}
                    piles |= {column(0): pile(run), column(1): pile(f"2H {_above(run, count)}")}
                    piles |= {column(n): pile("KS") for n in range(2, 7 - empty)}
                    game = laid(Reading(1, FREECELL), piles)
                    yield from drag(game, Move(column(0), count, to), stops=1)


def _above(run: str, count: int) -> str:
    """Return a card the last ``count`` of ``run`` go on: the one above them, its suit's twin."""
    under = run.split()[-count - 1]
    twins = {"C": "S", "S": "C", "D": "H", "H": "D"}
    return under[:-1] + twins[under[-1]]


def drawn(*, upright: bool) -> Iterator[Look]:
    """Draw every card, up, covered and carried, on every back, and long columns squeezed."""
    for back in BACKS:
        teller = Teller(12, back.key)
        for first in range(0, 52, 13):
            cards = tuple(Card(rank, SUITS[first // 13]) for rank in range(1, 14))
            for down in (0, 6, 13):
                game = Reading(1, KLONDIKE, teller, upright=upright)
                laid(game, {column(1): Pile(cards, down), column(3): Pile(cards[:1], min(down, 1)),
                            STOCK: Pile(cards[3:5], 2), WASTE: Pile(cards[5:10])})  # fmt: skip
                yield seen(game)
                yield seen(game, light=True)


def backed() -> Iterator[str | Look]:
    """Change the card back all the way round at every level, picked wrong ones too."""
    for level in range(-1, 14):
        for picked in ("stars", "eye", "orrery", "no such back"):
            kept: list[str] = []
            game = Reading(1, FREECELL, Teller(level, picked, kept.append))
            for _ in range(7):
                push(game, Button.BACKS)
                yield repr((game.back, kept, game.teller.next_back))
            yield seen(game)


def deals() -> Iterator[str]:
    """Say what each game deals, for a spread of seeds, and one it doesn't know."""
    for variant in (*GAMES, "no such game"):
        for seed in (*range(0, 5000, 61), -7):
            game = Reading(seed, variant)
            yield repr((game.variant, game.deal, game.table, game.finish, game.stuck))
    for variant in GAMES:
        yield repr((winnable(variant), deal_number(variant, 1999), deal_number(variant, 2000)))


def finished(variant: str) -> Iterator[str | Look]:
    """Finish with cards still in the stock or the cells, trying everything meanwhile."""
    piles = homes(hearts=11, spades=10, diamonds=12, clubs=13)
    left = {column(0): pile("KS QH"), column(1): pile("KD")}
    if variant == FREECELL:
        left |= {cell(1): pile("QS"), cell(3): pile("JS"), column(5): pile("KH")}
    else:
        left |= {STOCK: pile("QS JS", 2), WASTE: pile("KH")}
    game = laid(Reading(5, variant), {**piles, **left})
    yield from shown(game)
    push(game, Button.HINT)
    for button in Button:
        push(game, button)
        game.press(Control.DOWN)
        game.release(Control.DOWN)
        game.grab(*at(game, column(1)))
        game.lose()
        yield from _each_step(game, 4)
    yield from _each_step(game, 120)
    assert game.phase is Phase.OVER
    game.point(*at(game, STOCK if variant != FREECELL else column(1)))
    yield from shown(game)


def homes_met() -> Iterator[str | Look]:
    """Drop each ace on each home, and take a card back down from one."""
    for suit in "HSDC":
        for to in SUITS:
            game = laid(Reading(1), {column(0): pile(f"A{suit}")})
            yield from drag(game, Move(column(0), 1, home_of(to)))
            yield from watched(game, 20)
    game = laid(Reading(1), {**homes(hearts=4), column(2): pile("5S")})
    yield from drag(game, Move(home_of(SUITS[0]), 1, column(2)))
    game.point(*at(game, home_of(SUITS[0])))
    yield from watched(game, 60)


SCENES: dict[str, Scene] = {
    **{f"{variant} won by {by}, {shape}, seed {seed}":
       partial(won, seed, variant, upright=upright, by=by)
       for variant in GAMES for shape, upright in SHAPES.items()
       for seed, by in enumerate(("dragging", "tapping", "keys"), start=3 * upright)},
    **{f"{variant} muddled, {shape}, seed {seed}":
       partial(muddled, seed, variant, upright=upright)
       for variant in GAMES for shape, upright in SHAPES.items()
       for seed in range(10 + 5 * upright, 15 + 5 * upright)},
    **{f"the stock turned, {variant}": partial(round_the_stock, variant)
       for variant in (KLONDIKE, KLONDIKE_THREE)},
    **{f"{variant} tapped all over, {shape}": partial(tapped, variant, upright=upright)
       for variant in (KLONDIKE, FREECELL) for shape, upright in SHAPES.items()},
    **{f"{variant} dragged everywhere, {shape}": partial(dragged, variant, upright=upright)
       for variant in (KLONDIKE, FREECELL) for shape, upright in SHAPES.items()},
    "glides, hints and refusals, step by step": glided,
    "tapped twice": double_clicked,
    **{f"every button, level {level}": partial(buttoned, level) for level in (1, 2, 12)},
    "every kind of hint": hinted,
    "room in FreeCell": roomy,
    **{f"every card and back, {shape}": partial(drawn, upright=upright)
       for shape, upright in SHAPES.items()},
    "the backs at each level": backed,
    "the deals": deals,
    **{f"{variant} finished": partial(finished, variant) for variant in (KLONDIKE, FREECELL)},
    "aces on every home": homes_met,
}  # fmt: skip
"""Every scene, by its name."""
