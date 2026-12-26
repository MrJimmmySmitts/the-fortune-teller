"""The desktop window and the phone's screen, opened unseen."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class FrameTests(unittest.TestCase):
    def test_the_window_opens_draws_and_a_card_is_dragged_with_the_mouse(self) -> None:
        from arcadeshell.qt.app import GameWindow
        from PySide6.QtCore import QPoint, Qt
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QApplication
        from tables import column, laid, pile

        from fortuneteller.app import APP
        from fortuneteller.reading import Reading

        QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as folder:
            window = GameWindow(APP, Path(folder) / "save.json", seed=3)
            window.show()
            self.assertEqual(window.level.text(), "Teller 1 · 0/1 wins")
            view = window.page.view
            game = view.game
            assert isinstance(game, Reading)
            laid(game, {column(0): pile("7H"), column(1): pile("8S"), column(2): pile("8C")})

            def at(index: int) -> QPoint:
                corner = game.top.layout.spots[column(index)]
                x, y = view.fit().to_screen(corner.x + 3, corner.y + 3)
                return QPoint(round(x), round(y))

            QTest.mousePress(view, Qt.MouseButton.LeftButton, pos=at(0))
            QTest.mouseMove(view, at(2))
            self.assertFalse(view.grab().isNull())
            QTest.mouseRelease(view, Qt.MouseButton.LeftButton, pos=at(2))
            self.assertEqual(game.top.table[column(2)], pile("8C 7H"))
            window.close()

    def test_main_runs_the_window(self) -> None:
        from fortuneteller.desktop import main as desktop

        with mock.patch.object(desktop, "run", return_value=0) as run:
            self.assertEqual(desktop.main(["--seed", "2"]), 0)
        run.assert_called_once_with(desktop.APP, ["--seed", "2"])

    def test_the_phone_stands_the_table_upright(self) -> None:
        import flet as ft

        from fortuneteller.phone import app as phone
        from fortuneteller.reading import Reading

        page = mock.Mock()
        page.platform_brightness = ft.Brightness.DARK
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.dict(os.environ, {"FORTUNETELLER_HOME": folder}),
        ):
            opened = phone.main(page)
            opened.open()
            screen = opened.screen
            assert screen is not None
            screen.frame(1 / 60)
            game = screen.play.game
            assert isinstance(game, Reading)
            self.assertGreater(game.height, game.width)


if __name__ == "__main__":
    unittest.main()
