"""The drawing: every card, back and button, and only what shows."""

from __future__ import annotations

import unittest

from cardkit.cards import deck
from sketches import Recorder
from sketchkit.palette import Palette
from tables import column, homes, laid, pile, run

from fortuneteller.drawing import shades
from fortuneteller.drawing.backs import SIGNS, draw_back
from fortuneteller.drawing.faces import draw_face
from fortuneteller.drawing.game import draw_game
from fortuneteller.layout import Box, Button
from fortuneteller.palette import DARK, LIGHT
from fortuneteller.places import STOCK
from fortuneteller.reading import Reading
from fortuneteller.spec import look
from fortuneteller.teller import BACKS, Teller


def drawn(game: Reading) -> Recorder:
    sketch = Recorder()
    draw_game(sketch, game)  # type: ignore[arg-type]
    return sketch


def contrast(one: str, two: str) -> float:
    """Return the WCAG contrast of two colours."""

    def light(colour: str) -> float:
        parts = [int(colour[at : at + 2], 16) / 255 for at in (1, 3, 5)]
        r, g, b = (p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in parts)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((light(one), light(two)))
    return (high + 0.05) / (low + 0.05)


class CardTests(unittest.TestCase):
    def test_every_face_and_back_draws_and_a_covered_one_draws_less(self) -> None:
        box = Box(0, 0, 10, 14)
        for card in deck():
            whole, covered = Recorder(), Recorder()
            draw_face(whole, card, box)  # type: ignore[arg-type]
            draw_face(covered, card, box, covered=True)  # type: ignore[arg-type]
            self.assertEqual(whole.words(), [card.letter])
            self.assertLess(len(covered.calls), len(whole.calls))
        self.assertEqual(set(SIGNS), {back.key for back in BACKS})
        for back in BACKS:
            whole, covered = Recorder(), Recorder()
            draw_back(whole, back, box)  # type: ignore[arg-type]
            draw_back(covered, back, box, covered=True)  # type: ignore[arg-type]
            self.assertEqual(len(covered.calls), 1)
            self.assertGreater(len(whole.calls), 2)

    def test_what_is_printed_reads_on_what_its_printed_on(self) -> None:
        def check(colours: Palette, ink: str, on: str) -> None:
            self.assertGreaterEqual(contrast(ink, on), 4.5, (colours.name, ink, on))

        for colours in (LIGHT, DARK):
            for card in deck()[::13]:
                check(colours, shades.ink(card, colours), shades.face(colours))
            check(colours, colours.muted, shades.cloth(colours))
            check(colours, colours.muted, colours.raised)
            check(colours, colours.on_primary, colours.primary)


class TableTests(unittest.TestCase):
    def test_a_deal_shows_its_seven_cards_and_the_buttons_but_nothing_face_down(self) -> None:
        game = Reading(1)
        words = drawn(game).words()
        up = [game.table[column(n)].cards[-1].letter for n in range(7)]
        self.assertEqual(words[:7], up)
        for button in Button:
            self.assertIn(button.value, words)
        self.assertIn(f"Deal {game.deal}", words)
        self.assertIn("New at level 2", words)

    def test_only_the_last_three_turned_cards_are_drawn(self) -> None:
        game = laid(Reading(1), {STOCK: pile("AC 2C 3C 4C 5C 6C", 6)})
        for _ in range(5):
            game.push(Button.HINT)
            game.point(game.layout.spots[STOCK].x + 1, game.layout.spots[STOCK].y + 1)
        run(game, 1)
        words = drawn(game).words()
        self.assertEqual(words[:3], ["4", "3", "2"])

    def test_hint_becomes_finish_when_only_tidying_is_left(self) -> None:
        nearly = homes(hearts=13, spades=13, diamonds=13, clubs=12)
        game = laid(Reading(1), {**nearly, column(0): pile("KC")})
        words = drawn(game).words()
        self.assertIn("Finish", words)
        self.assertNotIn("Hint", words)
        game.finish_up()
        run(game, 1)
        self.assertIn("Every card is home", drawn(game).words())

    def test_hints_refusals_and_carried_cards_draw(self) -> None:
        game = laid(Reading(1, "freecell", Teller(9)), {column(0): pile("9C AH"),
                                                        column(1): pile("8H")})  # fmt: skip
        plain = len(drawn(game).calls)
        game.ask_hint()
        self.assertEqual(len(drawn(game).calls), plain + 2, "the ace, and where it goes")
        game.refused = (game.table[column(1)].cards[-1],)
        self.assertEqual(len(drawn(game).calls), plain + 3)
        at = game.layout.spots[column(1)]
        game.grab(at.x + 1, at.y + 1)
        game.aim(at.x + 30, at.y + 30)
        self.assertEqual(drawn(game).words()[2], "8", "drawn last, over the rest")

    def test_it_only_looks_different_when_something_changes(self) -> None:
        game = Reading(1)
        game.start()
        before = look(game)
        run(game, 1)
        self.assertEqual(look(game), before)
        game.push(Button.HINT)
        self.assertNotEqual(look(game), before)


if __name__ == "__main__":
    unittest.main()
