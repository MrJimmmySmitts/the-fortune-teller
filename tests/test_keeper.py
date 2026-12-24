"""The save (hostile ones refused) and the keeper: wins noted, records, the level, the back."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from recordkit.book import RecordBook
from recordkit.entry import Entry
from savekit.check import DamagedError

from fortuneteller.keeper import Keeper, level_text, record_lines
from fortuneteller.palette import DARK
from fortuneteller.reading import Reading
from fortuneteller.save import MOST_BYTES, RANKING, Save, load, save_dir, store
from fortuneteller.spec import SPEC


class SaveTests(unittest.TestCase):
    def test_it_round_trips(self) -> None:
        records = RecordBook()
        records.note("freecell", Entry(52, 300.0, won=True), RANKING)
        save = Save("freecell", "moon", records, {"freecell": 2, "klondike": 1})
        self.assertEqual(Save.from_dict(save.to_dict()), save)
        self.assertEqual(save.wins, 3)

    def test_hostile_saves_are_refused(self) -> None:
        hostile: tuple[object, ...] = (
            [],
            "save",
            {"version": 2},
            {"version": 1, "variant": "'; DROP TABLE saves; --"},
            {"version": 1, "variant": ["klondike"]},
            {"version": 1, "back": "../../etc/passwd"},
            {"version": 1, "won": {"poker": 3}},
            {"version": 1, "won": {"klondike": "lots"}},
            {"version": 1, "won": {"klondike": -1}},
            {"version": 1, "won": {"klondike": 10**13}},
            {"version": 1, "won": {f"g{n}": 1 for n in range(100)}},
            {"version": 1, "records": {"poker": []}},
            {"version": 1, "records": "fast"},
        )
        for data in hostile:
            with self.subTest(data=str(data)[:40]), self.assertRaises(DamagedError):
                Save.from_dict(data)

    def test_a_damaged_file_is_put_aside_and_the_teller_starts_afresh(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "save.json"
            path.write_text("{not json", encoding="utf-8")
            save, why = load(path)
            self.assertEqual(save, Save())
            self.assertIn("damaged", why)
            self.assertTrue((Path(folder) / "save.json.damaged").exists())
            path.write_text(json.dumps({"version": 1, "pad": "x" * MOST_BYTES}), "utf-8")
            self.assertIn("damaged", load(path)[1], "too big")
            store(path, Save(back="sun"))
            self.assertEqual(load(path), (Save(back="sun"), ""))

    def test_where_it_is_kept(self) -> None:
        self.assertEqual(save_dir({"FORTUNETELLER_HOME": "/tmp/x"}, "linux"), Path("/tmp/x"))
        self.assertEqual(save_dir({"APPDATA": "C:/A"}, "win32").name, "TheFortuneTeller")


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "save.json"
        self.said: list[str] = []
        self.changes: list[bool] = []
        self.keeper = Keeper(self.path, DARK, self.said.append, lambda: self.changes.append(True))

    def won_in(self, seconds: int, variant: str = "klondike") -> Reading:
        game = Reading(1, variant)
        game.ticks, game.moved, game.won = seconds * 120, 99, True
        game.end()
        return game

    def test_a_win_is_noted_and_raises_the_level(self) -> None:
        said = self.keeper.finished(SPEC, self.won_in(200), "klondike")
        self.assertEqual(said, "Won in 3:20, 99 moves: your fastest yet. New card back: Moon.")
        self.assertEqual(self.changes, [True])
        self.assertEqual(load(self.path)[0].won, {"klondike": 1}, "written at once")
        said = self.keeper.finished(SPEC, self.won_in(260), "klondike")
        self.assertEqual(said, "Won in 4:20, 99 moves.")
        self.assertEqual(len(self.keeper.records(SPEC, "klondike").entries), 2)
        self.assertEqual(record_lines(self.keeper)[0], "Klondike 1: fastest 3:20, won 2")
        self.assertEqual(record_lines(self.keeper)[2], "FreeCell: not won yet, won 0")
        self.assertEqual(level_text(self.keeper), "Teller 2 · 1/2 wins")

    def test_a_game_not_won_or_not_ours_is_not_noted(self) -> None:
        self.assertEqual(self.keeper.finished(SPEC, Reading(1), "klondike"), "")
        self.assertEqual(self.keeper.finished(SPEC, self.won_in(9), "poker"), "")
        self.assertEqual(self.keeper.save, Save())

    def test_the_game_and_the_back_picked_are_remembered(self) -> None:
        self.keeper.remember_variant(SPEC, "freecell")
        self.keeper.remember_variant(SPEC, "poker")
        self.keeper.save.won = {"klondike": 100}
        self.assertEqual(level_text(self.keeper), "Teller 12 · every card back open")
        Reading(1, "", self.keeper.player(SPEC)).change_back()
        again = Keeper(self.path, DARK, print)
        self.assertEqual(again.variant(SPEC), "freecell")
        self.assertEqual(again.player(SPEC).picked.key, "moon")

    def test_it_has_no_prizes_and_passes_on_what_is_said(self) -> None:
        self.assertIsNone(self.keeper.prize_earned(SPEC))
        self.keeper.say("Hm.")
        self.assertEqual(self.said, ["Hm."])

    def test_a_damaged_save_is_told(self) -> None:
        self.path.write_text("[]", encoding="utf-8")
        Keeper(self.path, DARK, self.said.append)
        self.assertIn("damaged", self.said[0])


if __name__ == "__main__":
    unittest.main()
