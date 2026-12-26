"""What's kept between games: wins, records, the level and the back; a hostile save refused."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from alloengine.keeper import Keeper

from fortuneteller.app import APP
from fortuneteller.palette import DARK
from fortuneteller.reading import Reading
from fortuneteller.spec import SPEC

OLD = {
    "version": 1,
    "variant": "freecell",
    "back": "moon",
    "records": {
        "klondike": {
            "ranking": "fastest",
            "entries": [
                {"score": 52, "seconds": 200.0, "won": True, "at": "2026-12-24T10:00:00+00:00"}
            ],
        }
    },
    "won": {"klondike": 2, "freecell": 1},
}
"""A save as version 0.1.0 wrote it."""


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "save.json"
        self.said: list[str] = []

    def keeper(self) -> Keeper:
        return APP.make_host(self.path, DARK, self.said.append, lambda: None)

    def won_in(self, seconds: int, variant: str = "klondike") -> Reading:
        game = Reading(1, variant)
        game.ticks, game.top.play.made, game.won = seconds * 120, 99, True
        game.end()
        return game

    def test_a_win_is_noted_and_raises_the_level(self) -> None:
        keeper = self.keeper()
        said = keeper.finished(SPEC, self.won_in(200), "klondike")
        self.assertEqual(said, "Won in 3:20, 99 moves: your fastest yet. New card back: Moon.")
        said = self.keeper().finished(SPEC, self.won_in(260), "klondike")
        self.assertEqual(said, "Won in 4:20, 99 moves.")
        again = self.keeper()
        self.assertEqual(again.lines()[0], "Klondike 1: fastest 3:20, won 2")
        self.assertEqual(again.lines()[2], "FreeCell: not won yet, won 0")
        self.assertEqual(again.level_text(), "Teller 2 · 1/2 wins")

    def test_a_game_not_won_is_not_noted(self) -> None:
        self.assertEqual(self.keeper().finished(SPEC, Reading(1), "klondike"), "")
        self.assertFalse(self.path.exists())

    def test_a_save_from_before_still_opens(self) -> None:
        self.path.write_text(json.dumps(OLD), "utf-8")
        keeper = self.keeper()
        self.assertEqual(self.said, [])
        self.assertEqual(keeper.level_text(), "Teller 3 · 0/3 wins")
        self.assertEqual(keeper.variant(SPEC), "freecell")
        self.assertEqual(keeper.player(SPEC).picked, "moon")
        self.assertEqual(keeper.lines()[0], "Klondike 1: fastest 3:20, won 2")
        self.assertEqual(keeper.save.to_dict(), OLD)

    def test_a_back_picked_at_the_table_is_kept(self) -> None:
        self.path.write_text(json.dumps({"version": 1, "won": {"klondike": 100}}), "utf-8")
        keeper = self.keeper()
        self.assertEqual(keeper.level_text(), "Teller 12 · every card back open")
        game = Reading(1, "", keeper.player(SPEC))
        game.point(*game.page.box_of("cards", game.frame.whole).centre)
        self.assertEqual(self.keeper().player(SPEC).picked, "moon")

    def test_a_hostile_save_is_put_aside_and_the_teller_starts_afresh(self) -> None:
        hostile: tuple[object, ...] = (
            [], {"version": 2}, {"version": 1, "variant": "'; DROP TABLE saves; --"},
            {"version": 1, "back": "../../etc/passwd"}, {"version": 1, "won": {"poker": 3}},
            {"version": 1, "won": {"klondike": -1}}, {"version": 1, "records": {"poker": []}},
        )  # fmt: skip
        for bad in hostile:
            with self.subTest(bad=bad):
                self.said.clear()
                self.path.write_text(json.dumps(bad), "utf-8")
                self.assertEqual(self.keeper().level_text(), "Teller 1 · 0/1 wins")
                self.assertIn("damaged", self.said[0])
                self.assertTrue(self.said[0].endswith("so you start afresh."))
                self.assertTrue(self.path.with_name("save.json.damaged").exists())

    def test_where_it_is_kept(self) -> None:
        with mock.patch.dict(os.environ, {"FORTUNETELLER_HOME": "elsewhere"}):
            self.assertEqual(APP.save_path(), Path("elsewhere") / "save.json")


if __name__ == "__main__":
    unittest.main()
