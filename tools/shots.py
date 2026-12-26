"""Draw a few moments of the game to pictures: ``python tools/shots.py [folder]`` (``task shots``).

Each is a game played by a few set moves, then drawn wide and upright, in the dark theme
and the light, to PNG files in ``.shots/`` (or ``folder``), to look at how a change draws
without playing to it. Qt draws them, but no window opens.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter
from sketchkit.fit import Fit
from sketchkit.qt.sketch import QtSketch

from fortuneteller.palette import DARK, LIGHT
from fortuneteller.reading import Reading
from fortuneteller.teller import BACKS, Teller

ROOT = Path(__file__).resolve().parent.parent
PIXELS = {False: (1240, 680), True: (396, 600)}


def played(game: Reading, moves: int) -> Reading:
    """Follow the hints for ``moves`` moves."""
    game.start()
    for _ in range(moves):
        move = game.top.advice.hint(game.top.play.solitaire, game.top.table)
        if move is None or not game.top.do(move):
            break
    for _ in range(60):
        game.step()
    return game


def moments(upright: bool) -> dict[str, Reading]:
    """Return the moments to draw, by name."""
    dealt = Reading(1, "klondike", Teller(1), upright=upright)
    three = played(Reading(5, "klondike3", Teller(12, "moon"), upright=upright), 25)
    three.ask()
    cells = played(Reading(3, "freecell", Teller(6, "eye"), upright=upright), 14)
    column = next(spot for spot in cells.top.table.spots("column") if cells.top.table[spot])
    at = cells.top.layout.corners(cells.top.table, column)[-1]
    cells.grab(at.x + 3, at.y + 3)
    cells.aim(at.x + 14, at.y + 9)
    won = Reading(7, "freecell", Teller(4, "sun"), upright=upright)
    won.start()
    play = won.top.play
    play.now = play.now.put({spot: pile.without(99) for spot, pile in play.now.piles.items()})
    won.ticks, play.made, won.won = 26000, 131, True
    won.end()
    return {"dealt": dealt, "three": three, "cells": cells, "won": won}


def draw(game: Reading, light: bool, path: Path) -> None:
    """Draw ``game`` to a PNG at ``path``."""
    width, height = PIXELS[game.height > game.width]
    image = QImage(width, height, QImage.Format.Format_ARGB32)
    colours = LIGHT if light else DARK
    image.fill(QColor(colours.bg))
    painter = QPainter(image)
    game.draw(QtSketch(painter, Fit.of(game.width, game.height, width, height, 8), colours))
    painter.end()
    image.save(str(path))


def main(arguments: list[str]) -> int:
    """Draw every moment, wide and upright, dark and light, and every card back."""
    folder = Path(arguments[0]) if arguments else ROOT / ".shots"
    folder.mkdir(parents=True, exist_ok=True)
    QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    for upright in (False, True):
        for name, game in moments(upright).items():
            for light in (False, True):
                shape = "upright" if upright else "wide"
                draw(game, light, folder / f"{name}-{shape}-{'light' if light else 'dark'}.png")
    for back in BACKS.each:
        draw(Reading(2, "klondike", Teller(12, back.key), upright=True), False,
             folder / f"back-{back.key}.png")  # fmt: skip
    print(f"Drew them in {folder}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
