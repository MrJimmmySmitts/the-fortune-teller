"""The layout: everything on the table and apart, and no toolkit in the game."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from tables import column, laid, pile

from fortuneteller.layout import Box, layout_for
from fortuneteller.places import Kind
from fortuneteller.reading import Reading
from fortuneteller.variants import RULES

SOURCE = Path(__file__).resolve().parent.parent / "src" / "fortuneteller"


class LayoutTests(unittest.TestCase):
    def test_places_and_buttons_are_on_the_table_and_apart(self) -> None:
        for rules in RULES.values():
            for upright in (False, True):
                layout = layout_for(rules.columns, rules.cells, upright=upright)
                boxes = [layout.box(at) for at in layout.spots.values()]
                boxes += layout.buttons.values()
                whole = Box(0, 0, layout.width, layout.height)
                for n, box in enumerate(boxes):
                    self.assertAlmostEqual(box.shared(whole), box.width * box.height)
                    for other in boxes[n + 1 :]:
                        self.assertEqual(box.shared(other), 0)

    def test_the_longest_columns_stay_clear_of_the_bottom(self) -> None:
        run = "KS QH JS 10H 9S 8H 7S 6H 5S 4H 3S 2H"
        above = "KD KC QD QC JD JC"
        longest = {"klondike": f"{above} {run}", "freecell": f"{above} AC {run}"}
        for variant, cards in longest.items():
            for upright in (False, True):
                game = Reading(1, variant, upright=upright)
                laid(game, {column(0): pile(cards, 6 if variant == "klondike" else 0)})
                corners = game.layout.corners(game.table, column(0))
                last = corners[-1].y + game.layout.card.y
                self.assertLessEqual(last, game.layout.bottom + 0.001)
                step = corners[-1].y - corners[-2].y
                self.assertGreater(step / game.layout.card.y, 0.1, "enough to read and touch")

    def test_phone_cards_are_wide_enough_for_a_finger(self) -> None:
        """On a phone 360 pixels wide, with the shell's margins."""
        for rules in RULES.values():
            layout = layout_for(rules.columns, rules.cells, upright=True)
            columns = [at.x for place, at in layout.spots.items() if place.kind is Kind.COLUMN]
            pitch = columns[1] - columns[0]
            self.assertGreaterEqual(pitch * 344 / layout.width, 40)
            for box in layout.buttons.values():
                self.assertGreaterEqual(box.height * 344 / layout.width, 36)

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
