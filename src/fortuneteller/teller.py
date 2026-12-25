"""Who's at the table: the :class:`Teller`, their level, and the backs of their cards.

The level changes nothing about how the game plays: it only opens card backs (:data:`BACKS`). On
its own the game raises it with the deals won (:mod:`fortuneteller.progress`); an app may bring
its own instead (a character's level). The back picked is kept by whoever brings the teller.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from arcadekit.unlocks import Unlock, Unlocks

BACKS = Unlocks(
    "card back",
    (
        Unlock("stars", "Stars"),
        Unlock("moon", "Moon", 2),
        Unlock("sun", "Sun", 4),
        Unlock("eye", "Eye", 6),
        Unlock("comet", "Comet", 9),
        Unlock("orrery", "Orrery", 12),
    ),
)
"""The card backs, in the order they open."""


def _forget(key: str) -> None:
    """Keep the back picked nowhere."""


@dataclass(frozen=True)
class Teller:
    """The player: their level, the back they picked, and how a new pick is kept."""

    level: int = 1
    back: str = "stars"
    keep: Callable[[str], None] = _forget

    @property
    def picked(self) -> str:
        """Return the back they play with: the one picked, if it's open (else the first)."""
        return BACKS.picked(self.back, self.level).key
