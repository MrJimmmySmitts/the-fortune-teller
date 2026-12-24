"""Who's at the table: the :class:`Teller`, their level, and the backs of their cards.

The level changes nothing about how the game plays: it only opens card backs
(:data:`BACKS`). On its own the game raises it with the deals won
(:mod:`fortuneteller.keeper`); an app may bring its own instead (a character's level). The
back picked is kept by whoever brings the teller (``keep``).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Back:
    """A card back: its key, its name, and the level it opens at."""

    key: str
    name: str
    level: int


STARS = Back("stars", "Stars", 1)
MOON = Back("moon", "Moon", 2)
SUN = Back("sun", "Sun", 4)
EYE = Back("eye", "Eye", 6)
COMET = Back("comet", "Comet", 9)
ORRERY = Back("orrery", "Orrery", 12)
BACKS = (STARS, MOON, SUN, EYE, COMET, ORRERY)
"""The card backs, in the order they open."""


def _forget(key: str) -> None:
    """Keep the back picked nowhere."""


@dataclass(frozen=True)
class Teller:
    """The player: their level, the back they picked, and how a new pick is kept."""

    level: int = 1
    back: str = STARS.key
    keep: Callable[[str], None] = _forget

    @property
    def backs(self) -> tuple[Back, ...]:
        """Return the backs open to them."""
        return tuple(back for back in BACKS if back.level <= max(self.level, 1))

    @property
    def picked(self) -> Back:
        """Return the back they play with: the one picked, if it's open (else the first)."""
        return next((back for back in self.backs if back.key == self.back), STARS)

    @property
    def next_back(self) -> Back | None:
        """Return the next back to open (``None``: they all have)."""
        return next((back for back in BACKS if back.level > max(self.level, 1)), None)


def after(teller: Teller, back: Back) -> Back:
    """Return the back after ``back`` of those open to ``teller``, round to the first."""
    backs = teller.backs
    return backs[(backs.index(back) + 1) % len(backs)]
