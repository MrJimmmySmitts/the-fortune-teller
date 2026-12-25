"""A game played by its taps, drags, keys and buttons."""

from __future__ import annotations

import unittest

from arcadekit.core import Control, Phase, replay
from cardkit.cards import Card
from cardkit.solitaire import STOCK, WASTE
from cardkit.table import Spot
from cardkit.tabletop import GLIDE, Light
from tables import card, column, corners, home_of, homes, laid, pile, push, run, spots

from fortuneteller.reading import Reading
from fortuneteller.teller import Teller


def spot(game: Reading, place: Spot, number: int = -1) -> tuple[float, float]:
    """Return a point near the top of a card in the pile at ``place`` (the last, unless said)."""
    lying = corners(game, place) or [spots(game)[place]]
    return lying[number].x + 2, lying[number].y + 1


def tap(game: Reading, place: Spot, number: int = -1, *, alt: bool = False) -> None:
    game.point(*spot(game, place, number), alt=alt)


def drag(game: Reading, source: Spot, to: Spot, number: int = -1) -> None:
    game.grab(*spot(game, source, number))
    x, y = spot(game, to)
    game.aim(x, y)
    game.drop(x, y)


class TapTests(unittest.TestCase):
    def test_a_tapped_card_goes_where_it_can_and_the_clock_starts(self) -> None:
        game = laid(Reading(1), {column(0): pile("2C 7H", 1), column(4): pile("8S")})
        self.assertIs(game.phase, Phase.READY)
        tap(game, column(0))
        self.assertEqual(game.top.table[column(4)], pile("8S 7H"))
        self.assertIs(game.phase, Phase.PLAYING)
        self.assertEqual(game.moves, 1)

    def test_a_card_partway_up_a_run_takes_the_rest_with_it(self) -> None:
        game = laid(Reading(1), {column(0): pile("7H 6S 5D"), column(1): pile("7D")})
        tap(game, column(0), 1)
        self.assertEqual(game.top.table[column(1)], pile("7D 6S 5D"))

    def test_the_stock_turns_at_a_tap_as_fast_as_the_player_likes(self) -> None:
        game = Reading(1)
        for _ in range(3):
            tap(game, STOCK)
        self.assertEqual(len(game.top.table[WASTE]), 3)

    def test_a_double_click_moves_one_card_not_the_one_under_it_too(self) -> None:
        piles = {column(0): pile("2H AH")}
        game = laid(Reading(1), piles)
        at = spot(game, column(0))
        game.point(*at)
        game.point(*at)
        self.assertEqual(game.home, 1)
        run(game, 0.4)
        tap(game, column(0))
        self.assertEqual(game.home, 2, "a later tap is another tap")

    def test_the_second_button_only_sends_home(self) -> None:
        game = laid(Reading(1), {column(0): pile("7H"), column(1): pile("8S"),
                                 column(2): pile("AH")})  # fmt: skip
        tap(game, column(0), alt=True)
        self.assertEqual(game.moves, 0)
        tap(game, column(2), alt=True)
        self.assertEqual(game.home, 1)

    def test_a_card_with_nowhere_to_go_lights_red_a_moment(self) -> None:
        game = laid(Reading(1), {column(0): pile("7H")})
        tap(game, column(0))
        self.assertEqual(game.top.lit(), ({card("7H"): Light.REFUSED}, {}))
        run(game, 0.5)
        self.assertEqual(game.top.lit(), ({}, {}))
        self.assertEqual(game.moves, 0)

    def test_the_bare_table_and_empty_places_do_nothing(self) -> None:
        game = laid(Reading(1), {})
        game.point(0.1, 0.1)
        tap(game, column(3))
        self.assertIs(game.phase, Phase.READY)


class DragTests(unittest.TestCase):
    def test_cards_go_where_theyre_dropped_not_where_a_tap_would_send_them(self) -> None:
        game = laid(Reading(1), {column(0): pile("7H"), column(1): pile("8S"),
                                 column(2): pile("8C")})  # fmt: skip
        drag(game, column(0), column(2))
        self.assertEqual(game.top.table[column(2)], pile("8C 7H"))

    def test_while_theyre_carried_they_follow_the_pointer(self) -> None:
        game = laid(Reading(1), {column(0): pile("9H 7H 6S")})
        x, y = spot(game, column(0), 1)
        game.grab(x, y)
        before = game.top.where()
        game.aim(x + 10, y + 5)
        after = game.top.where()
        self.assertEqual(after[card("9H")], before[card("9H")])
        for name in ("7H", "6S"):
            moved = after[card(name)] - before[card(name)]
            self.assertAlmostEqual(moved.x, 10)
            self.assertAlmostEqual(moved.y, 5)

    def test_dropped_where_they_cant_go_or_nowhere_they_glide_back(self) -> None:
        game = laid(Reading(1), {column(0): pile("7H"), column(1): pile("8D")})
        for to in (column(1), column(5)):
            drag(game, column(0), to)
            self.assertEqual((game.top.table[column(0)], game.moves), (pile("7H"), 0))
            self.assertIn(card("7H"), game.top.gliding)
            run(game, 0.2)
            self.assertEqual(game.top.gliding, set())

    def test_an_ace_dropped_on_any_home_finds_its_own(self) -> None:
        game = laid(Reading(1), {column(0): pile("AC")})
        drag(game, column(0), home_of(card("AH").suit))
        self.assertEqual(game.top.table[home_of(card("AC").suit)], pile("AC"))

    def test_cards_that_dont_lift_stay_put(self) -> None:
        game = laid(Reading(1), {column(0): pile("2C 7H", 1), STOCK: pile("3H", 1)})
        for place in (STOCK, WASTE):
            game.grab(*spot(game, place))
            self.assertIsNone(game.top.carried)
            game.lose()
        game.grab(*spot(game, column(0), 0))
        self.assertIsNone(game.top.carried, "face down")

    def test_a_pause_midway_puts_them_back(self) -> None:
        game = laid(Reading(1), {column(0): pile("7H"), column(1): pile("8S")})
        game.grab(*spot(game, column(0)))
        game.let_go()
        self.assertIsNone(game.top.carried)
        self.assertEqual(game.top.table[column(0)], pile("7H"))


class ButtonTests(unittest.TestCase):
    def test_undo_goes_back_to_the_deal(self) -> None:
        game = Reading(3)
        dealt = game.top.table
        for _ in range(5):
            tap(game, STOCK)
        for _ in range(9):
            push(game, "undo")
        self.assertEqual(game.top.table, dealt)

    def test_restart_puts_the_deal_back_and_can_be_undone(self) -> None:
        game = Reading(3)
        dealt = game.top.table
        tap(game, STOCK)
        tap(game, STOCK)
        played = game.top.table
        push(game, "restart")
        self.assertEqual(game.top.table, dealt)
        push(game, "restart")
        push(game, "undo")
        self.assertEqual(game.top.table, played)

    def test_a_hint_lights_for_a_moment_and_a_move_clears_it(self) -> None:
        game = laid(Reading(1), {column(0): pile("AH"), STOCK: pile("2C", 1)})
        push(game, "hint")
        self.assertTrue(game.top.lit()[0])
        run(game, 3)
        self.assertFalse(game.top.lit()[0])
        push(game, "hint")
        tap(game, STOCK)
        self.assertFalse(game.top.lit()[0])

    def test_with_no_hint_or_no_move_it_says_so(self) -> None:
        game = laid(Reading(1), {column(0): pile("8S"), STOCK: pile("4H", 1)})
        self.assertIn("No moves left", game.note)
        game.top.stuck = False
        game.press(Control.USE)
        self.assertIn("No useful move", game.note)
        run(game, 3)
        self.assertEqual(game.note, "")

    def test_finish_takes_every_card_home_and_the_game_is_won(self) -> None:
        nearly = homes(hearts=13, spades=13, diamonds=12, clubs=10)
        game = laid(Reading(1), {**nearly, column(0): pile("KC QC JC"), column(1): pile("KD")})
        push(game, "hint")
        self.assertTrue(game.top.finishing)
        push(game, "undo")
        tap(game, column(0))
        game.press(Control.DOWN)
        run(game, 1)
        self.assertTrue(game.over and game.won)
        self.assertEqual(game.score, 52)
        self.assertEqual(game.top.gliding, set(), "the last card is at rest")
        push(game, "undo")
        self.assertEqual(game.home, 52)

    def test_the_card_back_changes_among_those_open_and_is_kept(self) -> None:
        kept: list[str] = []
        game = Reading(1, "", Teller(4, "moon", kept.append))
        self.assertEqual(game.look.key, "moon")
        push(game, "cards")
        push(game, "cards")
        self.assertEqual((game.look.key, kept), ("stars", ["sun", "stars"]))
        beginner = Reading(1, "", Teller(1, "orrery", kept.append))
        push(beginner, "cards")
        self.assertEqual((beginner.look.key, len(kept)), ("stars", 2), "only the one yet")


class KeyTests(unittest.TestCase):
    def test_the_keys_turn_undo_and_finish(self) -> None:
        game = Reading(1)
        game.press(Control.DOWN)
        self.assertEqual(len(game.top.table[WASTE]), 1)
        game.press(Control.ALT)
        self.assertEqual(len(game.top.table[WASTE]), 0)
        game.press(Control.BOOST)
        self.assertFalse(game.top.finishing, "not yet")

    def test_a_game_replays_exactly(self) -> None:
        live = Reading(11, "klondike3")
        for _ in range(4):
            tap(live, STOCK)
            run(live, 0.3)
        drag(live, WASTE, column(2))
        push(live, "hint")
        run(live, 0.3)
        again = replay(lambda seed: Reading(seed, "klondike3"), 11, live.inputs, live.ticks)
        self.assertEqual((again.top.table, again.moves), (live.top.table, live.moves))


class GlideTests(unittest.TestCase):
    def test_a_moved_card_glides_from_where_it_was_to_where_it_is(self) -> None:
        game = laid(Reading(1), {column(0): pile("7H"), column(4): pile("8S")})
        seven: Card = card("7H")
        start = game.top.where()[seven]
        tap(game, column(0))
        self.assertEqual(game.top.where()[seven], start)
        for _ in range(GLIDE):
            game.step()
        end = corners(game, column(4))[1]
        self.assertEqual(game.top.where()[seven], end)


if __name__ == "__main__":
    unittest.main()
