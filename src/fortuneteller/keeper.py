"""The game on its own, as arcadeshell's screens see it: a :class:`Keeper` (no toolkit).

It's the ``GameHost`` the window and the phone are given: the teller's level from the
deals won (on arcadekit's :class:`~arcadekit.growth.Levels`), the card back and the game
last picked, the records, and each win noted in the save (:mod:`fortuneteller.save`),
written at once.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

from arcadekit.growth import Levels, Progress
from recordkit.entry import Entry, utc_now
from recordkit.words import clock_text

from fortuneteller.reading import Reading
from fortuneteller.save import RANKING, load, store
from fortuneteller.teller import BACKS, Teller
from fortuneteller.variants import RULES, VARIANTS

if TYPE_CHECKING:
    from arcadekit.core import ArcadeGame
    from arcadeshell.spec import GameSpec
    from recordkit.board import Board
    from sketchkit.palette import Palette

LEVELS = Levels(step=1, top=BACKS[-1].level)
"""Level 2 takes a win, level 3 two more, level 4 three more, up to the last card back."""


class Keeper:
    """The save at ``path``, kept for the screens; ``changed`` hears of each win noted."""

    def __init__(
        self,
        path: Path,
        colours: Palette,
        tell: Callable[[str], None],
        changed: Callable[[], None] = lambda: None,
    ) -> None:
        """Read the save (a damaged one is put aside, and ``tell`` hears why)."""
        self.path = path
        self.colours = colours
        self.tell = tell
        self.changed = changed
        self.save, problem = load(path)
        if problem:
            tell(problem)

    @property
    def progress(self) -> Progress:
        """Return the teller's wins and level."""
        return Progress(LEVELS, self.save.wins)

    def player(self, spec: GameSpec[Any]) -> Teller:
        """Return who's playing: the teller, at their level, with the back they picked."""
        del spec
        return Teller(self.progress.level, self.save.back, self._keep_back)

    def _keep_back(self, key: str) -> None:
        self.save.back = key
        store(self.path, self.save)

    def variant(self, spec: GameSpec[Any]) -> str:
        """Return the game last picked."""
        del spec
        return self.save.variant

    def remember_variant(self, spec: GameSpec[Any], variant: str) -> None:
        """Remember ``variant`` as the game picked."""
        del spec
        if variant in RULES:
            self.save.variant = variant
            store(self.path, self.save)

    def records(self, spec: GameSpec[Any], variant: str) -> Board:
        """Return the ten fastest wins of ``variant``."""
        del spec
        return self.save.records.board(variant, RANKING)

    def finished(self, spec: GameSpec[Any], game: ArcadeGame, variant: str) -> str:
        """Note a win and write the save; return what to say about it."""
        del spec
        if not isinstance(game, Reading) or variant not in RULES or not game.won:
            return ""
        level, seconds = self.progress.level, game.seconds
        self.save.won[variant] = self.save.won.get(variant, 0) + 1
        entry = Entry(game.score, seconds, won=True, at=utc_now())
        best = self.save.records.note(variant, entry, RANKING) == 1
        store(self.path, self.save)
        self.changed()
        said = f"Won in {clock_text(seconds)}, {game.moved:,} moves"
        said += ": your fastest yet." if best else "."
        opened = [b.name for b in BACKS if level < b.level <= self.progress.level]
        return said + (f" New card back: {opened[0]}." if opened else "")

    def prize_earned(self, spec: GameSpec[Any]) -> str | None:
        """Keep no prizes: on its own, the game has none."""
        del spec
        return None

    def say(self, message: str) -> None:
        """Tell the player ``message``."""
        self.tell(message)


def level_text(keeper: Keeper) -> str:
    """Return the teller's level and how far into the next, such as ``Teller 2 · 1/2 wins``."""
    progress = keeper.progress
    if progress.top:
        return f"Teller {progress.level} · every card back open"
    into, needed = progress.into
    return f"Teller {progress.level} · {into}/{needed} wins"


def record_lines(keeper: Keeper) -> tuple[str, ...]:
    """Return each game's fastest win and how many were won, a line each."""
    lines = []
    for key, name in VARIANTS:
        best = keeper.save.records.board(key, RANKING).best
        fastest = "not won yet" if best is None else f"fastest {clock_text(best.seconds)}"
        lines.append(f"{name}: {fastest}, won {keeper.save.won.get(key, 0):,}")
    return tuple(lines)
