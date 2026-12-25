"""One game at the table: a :class:`Reading`, cardkit's solitaire game with a teller at it.

All of its play is the engine's (:class:`cardkit.game.SolitaireGame`). What's added is the
teller's: the look of the cards, the Cards button that changes their backs, and the ending.
"""

from __future__ import annotations

from typing import Any

from cardkit.frame import UPRIGHT, WIDE
from cardkit.game import SolitaireGame
from hudkit.buttons import Button
from hudkit.choosing import Chooser
from hudkit.pieces import Piece

from fortuneteller.drawing.ending import draw_ending
from fortuneteller.drawing.look import TarotLook
from fortuneteller.games import GAMES, known
from fortuneteller.teller import BACKS, Teller


class Reading(SolitaireGame):
    """One deal of one of the solitaires."""

    look: TarotLook

    def __init__(
        self, seed: int, variant: str = "", teller: Teller | None = None, *, upright: bool = False
    ) -> None:
        """Deal ``variant`` for ``teller``, laid out wide or ``upright``."""
        self.variant = known(variant)
        self.teller = teller or Teller()
        look = TarotLook(self.teller.picked)
        super().__init__(seed, GAMES[self.variant], look, frame=UPRIGHT if upright else WIDE)

    def buttons(self) -> list[Button[Any]]:
        """Return the usual three, and Cards, which turns to the next card back."""
        cards = Chooser[Reading](
            "cards", None, "Cards", BACKS,
            level=lambda game: game.teller.level,
            picked=lambda game: game.look.key,
            pick=Reading.change_back,
            live=lambda game: game.playable,
            **self.button_looks,
        )  # fmt: skip
        return [*super().buttons(), cards]

    def pieces(self) -> list[Piece[Any]]:
        """Return all that's on the table, and the ending over it."""
        return [*super().pieces(), Piece("ending", None, draw_ending, lambda game: game.over)]

    def change_back(self, key: str) -> None:
        """Turn to the card back ``key``, and keep it."""
        self.look.key = key
        self.teller.keep(key)
        self.redraw()
