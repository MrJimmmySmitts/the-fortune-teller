"""The rules: how each game is dealt, what goes where, and what can't."""

from __future__ import annotations

import unittest

from cardkit.dealing import shuffled
from cardkit.piles import Pile
from tables import card, cell, column, homes, pile

from fortuneteller.freecell import FreeCell, room
from fortuneteller.klondike import Klondike
from fortuneteller.places import STOCK, TURN, WASTE, Kind, Move, Place, Table, home_of
from fortuneteller.rules import Rules, bare


def table(rules: Rules, *columns: Pile, **heights: int) -> Table:
    """Return a table with ``columns`` and the homes built to ``heights``."""
    spare = [Pile()] * (rules.columns - len(columns))
    piles = {**bare([*columns, *spare], rules.cells), **homes(**heights)}
    if not rules.cells:
        piles |= {STOCK: Pile(), WASTE: Pile()}
    return Table(piles)


class DealTests(unittest.TestCase):
    def test_klondike_deals_a_staircase_its_last_cards_up_and_the_rest_to_the_stock(self) -> None:
        dealt = Klondike(1).deal(shuffled(5))
        columns = [dealt[place] for place in dealt.places(Kind.COLUMN)]
        self.assertEqual([len(each) for each in columns], [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual([len(each.up) for each in columns], [1] * 7)
        self.assertEqual((len(dealt[STOCK]), dealt[STOCK].down), (24, 24))

    def test_freecell_deals_every_card_face_up(self) -> None:
        dealt = FreeCell().deal(shuffled(5))
        columns = [dealt[place] for place in dealt.places(Kind.COLUMN)]
        self.assertEqual([len(each) for each in columns], [7, 7, 7, 7, 6, 6, 6, 6])
        self.assertEqual(sum(each.down for each in columns), 0)

    def test_no_card_is_lost_or_dealt_twice(self) -> None:
        for rules in (Klondike(1), FreeCell()):
            dealt = rules.deal(shuffled(9))
            cards = [each for lying in dealt.piles.values() for each in lying.cards]
            self.assertEqual((len(cards), len(set(cards))), (52, 52))


class MoveTests(unittest.TestCase):
    rules = Klondike(1)

    def test_columns_go_down_in_turns_of_red_and_black(self) -> None:
        now = table(self.rules, pile("7H"), pile("6S"), pile("6D"), pile("5H"))
        self.assertTrue(self.rules.allows(now, Move(column(1), 1, column(0))))
        self.assertFalse(self.rules.allows(now, Move(column(2), 1, column(0))), "red on red")
        self.assertFalse(self.rules.allows(now, Move(column(3), 1, column(0))), "two lower")
        self.assertFalse(self.rules.allows(now, Move(column(0), 1, column(0))), "to itself")

    def test_homes_go_up_in_suit_each_in_its_own_place(self) -> None:
        now = table(self.rules, pile("2H"), pile("3H"), pile("AS"), hearts=1)
        hearts, spades = home_of(card("2H").suit), home_of(card("AS").suit)
        self.assertTrue(self.rules.allows(now, Move(column(0), 1, hearts)))
        self.assertFalse(self.rules.allows(now, Move(column(1), 1, hearts)))
        self.assertTrue(self.rules.allows(now, Move(column(2), 1, spades)))
        self.assertFalse(self.rules.allows(now, Move(column(2), 1, hearts)))

    def test_only_a_king_fills_a_klondike_column_and_any_card_a_freecell_one(self) -> None:
        for rules, queen in ((Klondike(1), False), (FreeCell(), True)):
            now = table(rules, pile("2C KH"), pile("2D QS"))
            self.assertTrue(rules.allows(now, Move(column(0), 1, column(5))))
            self.assertEqual(rules.allows(now, Move(column(1), 1, column(5))), queen)

    def test_a_run_moves_together_and_what_it_uncovers_turns_up(self) -> None:
        now = table(self.rules, pile("9C 2D 7H 6S", down=2), pile("8C"))
        after = self.rules.made(now, Move(column(0), 2, column(1)))
        self.assertEqual(after[column(1)], pile("8C 7H 6S"))
        self.assertEqual(after[column(0)], pile("9C 2D", down=1))
        self.assertFalse(self.rules.allows(now, Move(column(0), 3, column(1))), "face down")

    def test_cards_come_back_from_home_and_never_go_to_the_stock_or_waste(self) -> None:
        now = table(self.rules, pile("4S"), hearts=3)
        self.assertTrue(self.rules.allows(now, Move(home_of(card("3H").suit), 1, column(0))))
        for place in (STOCK, WASTE, cell(0)):
            self.assertFalse(self.rules.allows(now, Move(column(0), 1, place)))


class StockTests(unittest.TestCase):
    def test_it_turns_one_or_three_and_goes_round(self) -> None:
        for draw, tops in ((1, ["AH", "2H", "3H", "4H"]), (3, ["3H", "4H"])):
            rules = Klondike(draw)
            now = table(rules).put({STOCK: pile("4H 3H 2H AH", down=4)})
            shown = []
            while now[STOCK]:
                now = rules.made(now, TURN)
                shown.append(now[WASTE].top)
            self.assertEqual(shown, [card(name) for name in tops])
            again = rules.made(now, TURN)
            self.assertEqual(again[STOCK], pile("4H 3H 2H AH", down=4), "back as it was")

    def test_with_nothing_in_it_or_no_stock_at_all_it_doesnt_turn(self) -> None:
        self.assertFalse(Klondike(1).allows(table(Klondike(1)), TURN))
        self.assertFalse(FreeCell().allows(table(FreeCell()), TURN))


class FreeCellTests(unittest.TestCase):
    rules = FreeCell()

    def test_a_cell_holds_one_card(self) -> None:
        now = table(self.rules, pile("9C 8H")).put({cell(0): pile("2S")})
        self.assertFalse(self.rules.allows(now, Move(column(0), 1, cell(0))))
        self.assertTrue(self.rules.allows(now, Move(column(0), 1, cell(1))))
        self.assertFalse(self.rules.allows(now, Move(column(0), 2, cell(1))))
        self.assertFalse(self.rules.allows(now, Move(column(0), 1, cell(4))), "no fifth cell")

    def test_the_room_there_is_says_how_long_a_run_moves(self) -> None:
        full = [pile("KS")] * 7
        now = table(self.rules, *full)
        self.assertEqual(room(now, column(0)), 10, "four cells, and an empty column")
        self.assertEqual(room(now, column(7)), 5, "the empty column is where they're going")
        long = table(self.rules, pile("6H 5S 4D"), pile("7C"), *[pile("KS")] * 6)
        filled = long.put({cell(n): pile("2C") for n in range(3)})
        move = Move(column(0), 3, column(1))
        self.assertTrue(self.rules.allows(long, move))
        self.assertFalse(self.rules.allows(filled, move), "room for two")


class TableTests(unittest.TestCase):
    def test_tables_alike_are_the_same_and_a_move_leaves_the_old_one(self) -> None:
        rules = Klondike(1)
        first, second = rules.deal(shuffled(3)), rules.deal(shuffled(3))
        self.assertEqual((first, hash(first)), (second, hash(second)))
        self.assertNotEqual(rules.made(first, TURN), first)
        self.assertEqual(first, second)
        self.assertEqual(first[Place(Kind.CELL, 9)], Pile())


if __name__ == "__main__":
    unittest.main()
