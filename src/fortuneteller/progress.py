"""What the game keeps between games when it's an app of its own: :data:`PROGRESSION`.

Each deal won counts, by game. They raise the teller's level, which opens card backs; the engine
keeps the save (:class:`alloengine.keeper.Keeper`).
"""

from __future__ import annotations

from functools import partial

from alloengine.keeper import Keeper
from alloengine.progress import Noted, PerVariant, Pick, Progression
from arcadekit.growth import Levels
from recordkit.words import clock_text

from fortuneteller.games import VARIANTS
from fortuneteller.reading import Reading
from fortuneteller.teller import BACKS, Teller

WON = PerVariant("won", lambda _game: 1)
BACK = Pick("back", BACKS)
LEVELS = Levels(step=1, top=BACKS.each[-1].level)
"""Level 2 takes a win, level 3 two more, level 4 three more, up to the last card back."""


def _won(game: Reading) -> bool:
    return game.won


def _teller(keeper: Keeper) -> Teller:
    return Teller(keeper.progress.level, keeper.picked(BACK), partial(keeper.pick, BACK))


def _says(noted: Noted) -> str:
    said = f"Won in {clock_text(noted.entry.seconds)}, {noted.game.moves:,} moves"
    said += ": your fastest yet." if noted.best_yet else "."
    return said + "".join(f" New card back: {back.name}." for _kind, back in noted.opened[:1])


def _lines(keeper: Keeper) -> list[str]:
    """Return each game's fastest win and how many were won, a line each."""
    lines = []
    for key, name in VARIANTS:
        best = keeper.records(keeper.spec, key).best
        fastest = "not won yet" if best is None else f"fastest {clock_text(best.seconds)}"
        lines.append(f"{name}: {fastest}, won {WON.at(keeper.save, key):,}")
    return lines


PROGRESSION = Progression(
    counts=_won, xp=WON, levels=LEVELS, picks=(BACK,), player=_teller,
    who="Teller", unit="wins", top="every card back open", says=_says, lines=_lines,
    afresh="you start afresh",
)  # fmt: skip
