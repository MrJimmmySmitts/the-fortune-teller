"""The solitaires as they're described: how each is dealt, what goes where, and its hints."""

from __future__ import annotations

import unittest

from cardkit.cards import KING
from cardkit.piles import Pile
from cardkit.solitaire import STOCK, TURN, WASTE, Move, Solitaire
from cardkit.table import Spot, Table
from tables import card, cell, column, corners, home_of, homes, laid, pile

from fortuneteller.games import (
    FREECELL,
    GAMES,
    KLONDIKE,
    KLONDIKE_THREE,
    VARIANTS,
    YUKON,
    known,
)
from fortuneteller.reading import Reading


def table(game: Solitaire, piles: dict[Spot, Pile]) -> Table:
    """Return a table with only ``piles``."""
    return Table({**{spot: Pile() for spot in game.deal(1).piles}, **piles})


class DealTests(unittest.TestCase):
    def test_klondike_deals_a_staircase_its_last_cards_up_and_the_rest_to_the_stock(self) -> None:
        dealt = KLONDIKE.deal(5)
        columns = [dealt[spot] for spot in dealt.spots("column")]
        self.assertEqual([len(each) for each in columns], [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual([len(each.up) for each in columns], [1] * 7)
        self.assertEqual((len(dealt[STOCK]), dealt[STOCK].down), (24, 24))
        self.assertEqual(KLONDIKE_THREE.deal(5), dealt)

    def test_freecell_deals_every_card_face_up(self) -> None:
        dealt = FREECELL.deal(5)
        columns = [dealt[spot] for spot in dealt.spots("column")]
        self.assertEqual([len(each) for each in columns], [7, 7, 7, 7, 6, 6, 6, 6])
        self.assertEqual(sum(each.down for each in columns), 0)
        self.assertEqual(len(dealt.spots("cell")), 4)

    def test_yukon_deals_every_card_five_up_on_each_column_but_the_first(self) -> None:
        dealt = YUKON.deal(5)
        columns = [dealt[spot] for spot in dealt.spots("column")]
        self.assertEqual([each.down for each in columns], [0, 1, 2, 3, 4, 5, 6])
        self.assertEqual([len(each.up) for each in columns], [1, 5, 5, 5, 5, 5, 5])
        self.assertEqual({spot.kind for spot in dealt.piles}, {"home", "column"})

    def test_a_number_always_deals_the_same_cards(self) -> None:
        """The lists of winnable deals go by these."""
        firsts = [card.letter + card.suit.value[0] for card in FREECELL.deal(1)[column(0)].cards]
        self.assertEqual(firsts, ["9s", "10s", "Kd", "6c", "4s", "5d", "Kc"])

    def test_each_is_offered_by_name_and_one_unknown_is_the_first(self) -> None:
        self.assertEqual(tuple(GAMES), tuple(key for key, _name in VARIANTS))
        self.assertEqual((known("freecell"), known("poker")), ("freecell", "klondike"))


class MoveTests(unittest.TestCase):
    def test_columns_go_down_in_turns_of_red_and_black(self) -> None:
        piles = {column(0): pile("7H"), column(1): pile("6S"), column(2): pile("6D"),
                 column(3): pile("5H")}  # fmt: skip
        for game in (KLONDIKE, FREECELL):
            now = table(game, piles)
            self.assertTrue(game.allows(now, column(1), 1, column(0)))
            self.assertFalse(game.allows(now, column(2), 1, column(0)), "red on red")
            self.assertFalse(game.allows(now, column(3), 1, column(0)), "two lower")

    def test_homes_go_up_in_suit_each_in_its_own_place(self) -> None:
        now = table(KLONDIKE, {**homes(hearts=1), column(0): pile("2H"), column(1): pile("3H"),
                               column(2): pile("AS")})  # fmt: skip
        hearts, spades = home_of(card("2H").suit), home_of(card("AS").suit)
        self.assertEqual((hearts.number, spades.number), (0, 1))
        self.assertTrue(KLONDIKE.allows(now, column(0), 1, hearts))
        self.assertFalse(KLONDIKE.allows(now, column(1), 1, hearts))
        self.assertTrue(KLONDIKE.allows(now, column(2), 1, spades))
        self.assertFalse(KLONDIKE.allows(now, column(2), 1, hearts))

    def test_only_a_king_fills_a_klondike_column_and_any_card_a_freecell_one(self) -> None:
        for game, queen in ((KLONDIKE, False), (FREECELL, True)):
            now = table(game, {column(0): pile("2C KH"), column(1): pile("2D QS")})
            self.assertEqual(now[column(0)].cards[-1].rank, KING)
            self.assertTrue(game.allows(now, column(0), 1, column(5)))
            self.assertEqual(game.allows(now, column(1), 1, column(5)), queen)

    def test_cards_come_back_from_home_and_never_go_to_the_stock_or_waste(self) -> None:
        now = table(KLONDIKE, {**homes(hearts=3), column(0): pile("4S"), WASTE: pile("5D")})
        self.assertTrue(KLONDIKE.allows(now, home_of(card("3H").suit), 1, column(0)))
        for spot in (STOCK, WASTE, cell(0)):
            self.assertFalse(KLONDIKE.allows(now, column(0), 1, spot))

    def test_the_stock_turns_one_or_three_and_freecell_has_none(self) -> None:
        piles = {STOCK: pile("4H 3H 2H AH", down=4)}
        for game, top in ((KLONDIKE, "AH"), (KLONDIKE_THREE, "3H")):
            turned = game.turned(table(game, piles))
            assert turned is not None
            self.assertEqual(turned[WASTE].top, card(top))
        self.assertIsNone(FREECELL.turned(FREECELL.deal(1)))

    def test_a_cell_holds_one_card_and_the_room_there_is_says_how_long_a_run_moves(self) -> None:
        now = table(FREECELL, {column(0): pile("6H 5S 4D"), column(1): pile("7C"),
                               **{column(n): pile("KS") for n in range(2, 8)}})  # fmt: skip
        self.assertTrue(FREECELL.allows(now, column(0), 1, cell(0)))
        self.assertFalse(FREECELL.allows(now, column(0), 2, cell(0)))
        self.assertTrue(FREECELL.allows(now, column(0), 3, column(1)))
        full = now.put({cell(n): pile("2C") for n in range(3)})
        self.assertFalse(FREECELL.allows(full, column(0), 1, cell(0)))
        self.assertFalse(FREECELL.allows(full, column(0), 3, column(1)), "room for two")


class YukonTests(unittest.TestCase):
    def test_any_face_up_card_moves_with_whatever_is_on_it(self) -> None:
        now = table(YUKON, {column(0): pile("2C 7H KD 3S", 1), column(1): pile("8S")})
        self.assertTrue(YUKON.allows(now, column(0), 3, column(1)), "the seven fits, so all go")
        self.assertFalse(YUKON.allows(now, column(0), 2, column(1)), "the king doesn't")
        self.assertFalse(YUKON.allows(now, column(0), 4, column(1)), "one's face down")
        self.assertTrue(YUKON.allows(now, column(0), 2, column(5)), "a king fills a column")
        self.assertFalse(YUKON.allows(now, column(0), 3, column(5)))

    def test_moving_them_turns_the_next_up_and_keeps_their_order(self) -> None:
        game = laid(
            Reading(1, "yukon"), {column(0): pile("2C 7H KD 3S", 1), column(1): pile("8S")}
        )
        self.assertTrue(game.top.do(Move(column(0), 3, column(1))))
        self.assertEqual(game.top.table[column(1)], pile("8S 7H KD 3S"))
        self.assertEqual(game.top.table[column(0)], pile("2C"))
        game.undo()
        self.assertEqual(game.top.table[column(0)], pile("2C 7H KD 3S", 1))

    def test_a_tap_partway_up_a_muddle_takes_all_of_it(self) -> None:
        game = laid(Reading(1, "yukon"), {column(0): pile("7H KD 3S"), column(1): pile("8S")})
        corner = corners(game, column(0))[0]
        game.point(corner.x + 2, corner.y + 0.4)
        self.assertEqual(game.top.table[column(1)], pile("8S 7H KD 3S"))


class HintTests(unittest.TestCase):
    def test_klondike_turns_a_card_up_and_freecell_knows_its_cells(self) -> None:
        game = laid(Reading(1), {column(0): pile("2C 7H", 1), column(1): pile("8S")})
        self.assertEqual(game.top.ask(), Move(column(0), 1, column(1)))
        game = laid(Reading(1, "freecell"), {cell(0): pile("8H"), column(0): pile("9S")})
        self.assertEqual(game.top.ask(), Move(cell(0), 1, column(0)))
        piles = {column(n): pile("KC 5H 9D") for n in range(8)}
        self.assertEqual(laid(Reading(1, "freecell"), piles).top.ask(),
                         Move(column(0), 1, cell(0)))  # fmt: skip

    def test_three_at_a_time_a_card_never_on_top_is_no_use(self) -> None:
        piles = {column(0): pile("8S"), STOCK: pile("2C 7H 2S", 3)}
        self.assertEqual(laid(Reading(1), piles).top.ask(), TURN)
        self.assertIsNone(laid(Reading(1, "klondike3"), piles).top.ask())


if __name__ == "__main__":
    unittest.main()
