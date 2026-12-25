"""The table: everything on it and apart, wide and upright, and no toolkit in the game."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from tables import column, corners, laid, pile, spots

from fortuneteller.games import GAMES
from fortuneteller.reading import Reading

SOURCE = Path(__file__).resolve().parent.parent / "src" / "fortuneteller"


class LayoutTests(unittest.TestCase):
    def test_piles_and_buttons_are_on_the_table_and_apart(self) -> None:
        for variant in GAMES:
            for upright in (False, True):
                game = Reading(1, variant, upright=upright)
                boxes = [game.top.layout.box(at) for at in spots(game).values()]
                boxes += game.frame.buttons(4)
                for n, box in enumerate(boxes):
                    self.assertAlmostEqual(box.shared(game.frame.whole), box.width * box.height)
                    for other in boxes[n + 1 :]:
                        self.assertEqual(box.shared(other), 0)

    def test_the_longest_columns_stay_clear_of_the_bottom(self) -> None:
        run = "KS QH JS 10H 9S 8H 7S 6H 5S 4H 3S 2H"
        above = "KD KC QD QC JD JC"
        longest = {"klondike": f"{above} {run}", "freecell": f"{above} AC {run}",
                   "yukon": f"{above} {run} {above}"}  # fmt: skip
        for variant, cards in longest.items():
            for upright in (False, True):
                game = Reading(1, variant, upright=upright)
                laid(game, {column(0): pile(cards, 0 if variant == "freecell" else 6)})
                lying, high = corners(game, column(0)), game.top.layout.card.y
                self.assertLessEqual(lying[-1].y + high, game.top.layout.bottom + 0.001)
                step = (lying[-1].y - lying[-2].y) / high
                self.assertGreater(step, 0.1, "enough to read and touch")

    def test_phone_cards_are_wide_enough_for_a_finger(self) -> None:
        """On a phone 360 pixels wide, with the shell's margins."""
        for variant in GAMES:
            game = Reading(1, variant, upright=True)
            pitch = spots(game)[column(1)].x - spots(game)[column(0)].x
            self.assertGreaterEqual(pitch * 344 / game.width, 40)
            for box in game.frame.buttons(4):
                self.assertGreaterEqual(box.height * 344 / game.width, 36)

    def test_only_desktop_and_phone_use_a_toolkit(self) -> None:
        for path in SOURCE.rglob("*.py"):
            if {"desktop", "phone"} & set(path.relative_to(SOURCE).parts):
                continue
            for node in ast.walk(ast.parse(path.read_text("utf-8"))):
                names = []
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                if isinstance(node, ast.ImportFrom):
                    names = [node.module or ""]
                for name in names:
                    self.assertNotIn(name.split(".")[0], {"PySide6", "flet"}, path.name)


if __name__ == "__main__":
    unittest.main()
