"""The table's buttons: each tapped where it's drawn, saying what a tap would do."""

from __future__ import annotations

import unittest
from typing import Any

from cardkit.solitaire import STOCK
from sketches import Recorder
from tables import column, homes, laid, pile, push, spots

from fortuneteller.palette import DARK
from fortuneteller.reading import Reading
from fortuneteller.teller import Teller

KEYS = ("undo", "hint", "restart", "cards")


def drawn(game: Reading, key: str) -> tuple[list[str], dict[str, Any]]:
    """Return the words on the button ``key``, and how its box is drawn."""
    page, sketch = game.page, Recorder()
    piece = next(piece for piece in page.pieces if piece.key == key)
    piece.draw(sketch, page.box_of(key, game.frame.whole), game)  # type: ignore[arg-type]
    return sketch.words(), sketch.calls[0][2]


def turned(level: int = 1) -> Reading:
    """Return a game with a move made."""
    game = Reading(1, "", Teller(level))
    at = spots(game)[STOCK]
    game.point(at.x + 1, at.y + 1)
    return game


class ButtonTests(unittest.TestCase):
    def test_each_is_found_where_it_stands_wide_and_upright(self) -> None:
        for upright in (False, True):
            game = Reading(1, upright=upright)
            for key in KEYS:
                at = game.page.box_of(key, game.frame.whole).centre
                found = game.page.find(at, game.frame.whole, game)
                self.assertEqual(found and found[0].key, key)

    def test_undo_and_restart_wait_dimmed_for_a_move(self) -> None:
        for key in ("undo", "restart"):
            self.assertEqual(drawn(Reading(1), key)[1]["line"], DARK.border)
            self.assertEqual(drawn(turned(), key)[1]["line"], DARK.primary)

    def test_hint_offers_to_finish_brightly_then_dims_as_it_does(self) -> None:
        self.assertEqual(drawn(Reading(1), "hint")[0], ["Hint"])
        nearly = homes(hearts=13, spades=13, diamonds=13, clubs=11)
        game = laid(Reading(1), {**nearly, column(0): pile("KC QC")})
        words, box = drawn(game, "hint")
        self.assertEqual((words, box["fill"]), (["Finish"], DARK.primary))
        push(game, "hint")
        self.assertEqual(drawn(game, "hint")[1]["line"], DARK.border)

    def test_cards_names_the_back_or_says_when_the_first_new_one_opens(self) -> None:
        words, box = drawn(Reading(1), "cards")
        self.assertEqual((words, box["line"]), (["Cards", "New at level 2"], DARK.border))
        words, box = drawn(Reading(1, "", Teller(2, "moon")), "cards")
        self.assertEqual((words, box["line"]), (["Cards", "Moon"], DARK.primary))
        self.assertEqual(drawn(Reading(1, "", Teller(12)), "cards")[0], ["Cards", "Stars"])

    def test_none_is_live_once_its_over(self) -> None:
        game = turned(level=12)
        game.end()
        for key in KEYS:
            self.assertEqual(drawn(game, key)[1]["line"], DARK.border, key)


if __name__ == "__main__":
    unittest.main()
