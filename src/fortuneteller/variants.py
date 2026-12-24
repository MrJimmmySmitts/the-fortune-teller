"""The games there are to play: their keys, names and rules (no toolkit)."""

from __future__ import annotations

from fortuneteller.freecell import FreeCell
from fortuneteller.klondike import Klondike
from fortuneteller.rules import Rules

KLONDIKE = "klondike"
KLONDIKE_THREE = "klondike3"
FREECELL = "freecell"
VARIANTS = ((KLONDIKE, "Klondike 1"), (KLONDIKE_THREE, "Klondike 3"), (FREECELL, "FreeCell"))
"""Each game's key and name: Klondike turning one card at a time, or three, and FreeCell."""
RULES: dict[str, Rules] = {
    KLONDIKE: Klondike(1),
    KLONDIKE_THREE: Klondike(3),
    FREECELL: FreeCell(),
}


def known(variant: str) -> str:
    """Return ``variant`` if there's such a game, else the first."""
    return variant if variant in RULES else KLONDIKE
