"""The deals: every one listed can be won, by moves the game itself allows."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import winnable_deals

from fortuneteller.games import GAMES
from fortuneteller.reading import Reading


def winnable(variant: str) -> tuple[int, ...]:
    """Return the deals listed for ``variant``."""
    deals = GAMES[variant].deals
    assert deals is not None
    return deals().numbers


class DealTests(unittest.TestCase):
    def test_each_game_has_two_thousand_different_deals(self) -> None:
        for variant in GAMES:
            deals = winnable(variant)
            self.assertEqual((len(deals), len(set(deals))), (2000, 2000), variant)

    def test_a_seed_picks_a_listed_deal(self) -> None:
        for seed in (0, 1999, 2000, 2**31 - 1):
            self.assertIn(GAMES["klondike3"].number(seed), winnable("klondike3"))
        self.assertEqual(Reading(5, "freecell").deal, winnable("freecell")[5])

    def test_a_spread_of_them_is_won_by_playing_the_solution(self) -> None:
        """A few here; ``task deals:check`` solves a hundred of each."""
        for variant in GAMES:
            for index in (0, 700, 1999):
                with self.subTest(variant=variant, index=index):
                    game = Reading(index, variant)
                    moves = winnable_deals.solution(variant, game.deal)
                    assert moves is not None
                    game.start()
                    for move in moves:
                        self.assertTrue(game.top.do(move), move)
                    for _ in range(60):
                        game.step()
                    self.assertTrue(game.won)
                    self.assertTrue(game.over)


if __name__ == "__main__":
    unittest.main()
