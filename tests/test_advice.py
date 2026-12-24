"""Hints, where a tapped card goes, when a game is stuck, and when it can be finished."""

from __future__ import annotations

import unittest

from tables import card, cell, column, homes, laid, pile

from fortuneteller import advice
from fortuneteller.places import STOCK, TURN, WASTE, Move, home_of
from fortuneteller.reading import Reading


class HintTests(unittest.TestCase):
    def test_it_turns_a_card_up_from_the_deepest_column_first(self) -> None:
        game = laid(Reading(1), {column(0): pile("2C 7H", 1), column(1): pile("2D 3D 9C 7D", 3),
                                 column(2): pile("8S")})  # fmt: skip
        self.assertEqual(advice.hint(game.rules, game.table), Move(column(1), 1, column(2)))

    def test_a_card_that_can_go_home_comes_first(self) -> None:
        game = laid(Reading(1), {column(0): pile("AH"), column(1): pile("2C 7H", 1),
                                 column(2): pile("8S")})  # fmt: skip
        hinted = advice.hint(game.rules, game.table)
        self.assertEqual(hinted, Move(column(0), 1, home_of(card("AH").suit)))

    def test_the_stock_is_hinted_only_if_turning_it_leads_somewhere(self) -> None:
        useful = laid(Reading(1), {column(0): pile("8S"), STOCK: pile("7H 2C 2S", 3)})
        self.assertEqual(advice.hint(useful.rules, useful.table), TURN)
        empty = laid(Reading(1), {column(0): pile("8S"), STOCK: pile("4H 2C 2S", 3)})
        self.assertIsNone(advice.hint(empty.rules, empty.table))
        self.assertTrue(empty.stuck)

    def test_three_at_a_time_a_card_never_on_top_is_no_use(self) -> None:
        piles = {column(0): pile("8S"), STOCK: pile("2C 7H 2S", 3)}
        self.assertEqual(advice.hint(Reading(1).rules, laid(Reading(1), piles).table), TURN)
        three = laid(Reading(1, "klondike3"), piles)
        self.assertIsNone(advice.hint(three.rules, three.table))

    def test_a_face_down_card_is_never_given_away(self) -> None:
        """Two tables the player can't tell apart get the same hint."""
        for under in ("AH", "KD"):
            piles = {
                column(0): pile(f"{under} 7H", 1),
                column(1): pile("8S"),
                column(2): pile("3C 5D", 1),
                column(3): pile("6C"),
            }
            game = laid(Reading(1), piles)
            self.assertEqual(
                advice.hint(game.rules, game.table), Move(column(0), 1, column(1)), under
            )


class BestPlaceTests(unittest.TestCase):
    def test_home_then_a_column_with_cards_then_an_empty_one_then_a_cell(self) -> None:
        game = laid(Reading(1, "freecell"), {column(0): pile("9S 2H"), column(1): pile("3C"),
                                             **homes(hearts=1)})  # fmt: skip
        rules, table = game.rules, game.table

        def to(now: object = table) -> object:
            move = advice.best_place(rules, now, column(0), 1)  # type: ignore[arg-type]
            return move and move.to

        self.assertEqual(to(), home_of(card("2H").suit))
        table = table.put(homes())
        self.assertEqual(to(table), column(1))
        table = table.put({column(1): pile("9C")})
        self.assertEqual(to(table), column(2))
        table = table.put({column(n): pile("KC") for n in range(2, 8)})
        self.assertEqual(to(table), cell(0))
        table = table.put({cell(n): pile("KD") for n in range(4)})
        self.assertIsNone(to(table))

    def test_a_king_at_the_top_of_its_column_stays(self) -> None:
        game = laid(Reading(1), {column(0): pile("KS")})
        self.assertIsNone(advice.best_place(game.rules, game.table, column(0), 1))


class EndingTests(unittest.TestCase):
    def test_nothing_is_finished_while_a_card_lies_face_down(self) -> None:
        nearly = {**homes(hearts=13, spades=13, diamonds=13, clubs=11)}
        down = laid(Reading(1), {**nearly, column(0): pile("KC QC", 1)})
        self.assertIsNone(down.finish)
        up = laid(Reading(1), {**nearly, column(0): pile("KC QC")})
        assert up.finish is not None
        self.assertEqual(len(up.finish), 2)

    def test_the_stock_is_turned_for_the_last_cards(self) -> None:
        nearly = homes(hearts=13, spades=13, diamonds=13, clubs=10)
        game = laid(Reading(1), {**nearly, STOCK: pile("QC KC", 2), WASTE: pile("JC")})
        assert game.finish is not None
        self.assertEqual(game.finish.count(TURN), 2, "the king, then the queen under it")

    def test_a_card_in_the_way_means_theres_still_a_game_to_play(self) -> None:
        nearly = homes(hearts=13, spades=13, diamonds=13, clubs=11)
        game = laid(Reading(1, "freecell"), {**nearly, column(0): pile("QC KC")})
        self.assertIsNone(game.finish)


if __name__ == "__main__":
    unittest.main()
