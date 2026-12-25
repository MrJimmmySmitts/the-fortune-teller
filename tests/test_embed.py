"""Tests for what another app takes (Number Go Up): the game, never the standalone app."""

from __future__ import annotations

import subprocess
import sys
import unittest

STANDALONE = ("fortuneteller.progress", "fortuneteller.app",
              "fortuneteller.desktop", "fortuneteller.phone", "fortuneteller.__main__",
              "PySide6", "flet")  # fmt: skip


class EmbedTests(unittest.TestCase):
    def test_the_embedded_game_brings_in_no_toolkit_and_none_of_the_standalone_app(
        self,
    ) -> None:
        script = "import sys; import fortuneteller.embed; print(' '.join(sorted(sys.modules)))"
        run = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True
        )
        loaded = set(run.stdout.split())
        self.assertEqual(sorted(name for name in loaded if name.startswith(STANDALONE)), [])
        self.assertIn("fortuneteller.reading", loaded)

    def test_it_names_what_it_holds(self) -> None:
        from fortuneteller import embed

        for name in embed.__all__:
            self.assertTrue(hasattr(embed, name), name)
        self.assertEqual(embed.PHONE.key, embed.SPEC.key)
        self.assertTrue(embed.SPEC.timed and embed.SPEC.drags)
        game = embed.make(1, "freecell", embed.Teller(4))
        self.assertIsInstance(game, embed.Reading)
        self.assertEqual(game.teller.level, 4)
        upright = embed.make_upright(1, "klondike")
        self.assertGreater(upright.height, upright.width)
        self.assertEqual([key for key, _name in embed.VARIANTS],
                         ["klondike", "klondike3", "freecell", "yukon"])  # fmt: skip


if __name__ == "__main__":
    unittest.main()
