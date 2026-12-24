"""The Fortune Teller inside another app (Number Go Up): all it takes, in one place (no toolkit).

The game itself, without the standalone save, its progress or its keeper
(:mod:`fortuneteller.keeper`, :mod:`fortuneteller.save`) and without the apps
(:mod:`fortuneteller.desktop`, :mod:`fortuneteller.phone`): the host app keeps its own
player, save and menus.

- :data:`SPEC` (the table wide, for a computer) and :data:`PHONE` (upright).
- :class:`Teller` (who plays: their level, the card back they picked, and how the host
  keeps a new pick) and :data:`BACKS` (every back, with the level it opens at).
- :func:`make` and :func:`make_upright` (a deal), :data:`VARIANTS` (the games).
- :class:`Reading` (one deal being played).

``tests/test_embed.py`` checks that none of this brings in the standalone app.
"""

from __future__ import annotations

from fortuneteller.reading import Reading
from fortuneteller.spec import PHONE, SPEC, make, make_upright
from fortuneteller.teller import BACKS, Teller
from fortuneteller.variants import VARIANTS

__all__ = ["BACKS", "PHONE", "SPEC", "VARIANTS", "Reading", "Teller", "make", "make_upright"]
