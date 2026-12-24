"""The whole table drawn, for the spec: the places, every card that shows, and the buttons.

Cards at rest are drawn pile by pile, and only those that can be seen: the top of a stack,
the last few turned from the stock, and a column's covered cards only by their tops. Cards
gliding or carried come last, over everything.
"""

from __future__ import annotations

from arcadekit.vector import Vec
from cardkit.cards import Card
from sketchkit.sketch import Sketch

from fortuneteller.drawing import shades
from fortuneteller.drawing.backs import draw_back
from fortuneteller.drawing.faces import draw_face
from fortuneteller.drawing.table import draw_buttons, draw_ending, draw_glow, draw_spot
from fortuneteller.layout import WASTE_SHOWN
from fortuneteller.places import STOCK, TURN, WASTE, Kind, Place
from fortuneteller.reading import Reading


def draw_game(sketch: Sketch, game: Reading) -> None:
    """Draw ``game`` as it stands."""
    colours = sketch.colours
    sketch.box(0, 0, game.width, game.height, fill=shades.cloth(colours), line=colours.border,
               radius=1.5)  # fmt: skip
    where = game.where()
    moving = set(game.glides) | set(game.carried_cards())
    glows, spots = _lit(game, colours.amber, colours.red)
    over: list[tuple[Card, bool]] = []
    for place in game.layout.spots:
        pile = game.table[place]
        resting = []
        for number, card in enumerate(pile.cards):
            up = number >= pile.down
            if card in moving:
                over.append((card, up))
            else:
                resting.append((card, up))
        if place in spots:
            draw_glow(sketch, game.layout.box(game.layout.spots[place]), colours.amber)
        if place.kind is not Kind.COLUMN:
            resting = resting[-(WASTE_SHOWN if place == WASTE else 1) :]
        if not resting and not (game.over and place.kind is Kind.COLUMN):
            draw_spot(sketch, game, place)
        _draw_cards(sketch, game, resting, where, glows)
    _draw_cards(sketch, game, over, where, glows)
    draw_buttons(sketch, game)
    if game.over:
        draw_ending(sketch, game)


def _draw_cards(
    sketch: Sketch,
    game: Reading,
    cards: list[tuple[Card, bool]],
    where: dict[Card, Vec],
    glows: dict[Card, str],
) -> None:
    size = game.layout.card
    for number, (card, up) in enumerate(cards):
        at = where[card]
        box = game.layout.box(at)
        covered = False
        if number + 1 < len(cards):
            gap = where[cards[number + 1][0]] - at
            covered = abs(gap.x) < size.x * 0.6 and 0 <= gap.y < size.y * 0.5
        if card in glows:
            draw_glow(sketch, box, glows[card])
        if up:
            draw_face(sketch, card, box, covered=covered)
        else:
            draw_back(sketch, game.back, box, covered=covered)


def _lit(game: Reading, gold: str, red: str) -> tuple[dict[Card, str], set[Place]]:
    """Return the cards with a rim of light, and the empty places with one.

    Gold for a hint's cards and where they'd go, red for cards tapped with nowhere to go.
    """
    glows = dict.fromkeys(game.refused, red)
    spots: set[Place] = set()
    if game.hinted is None:
        return glows, spots
    source, count, to = game.hinted
    ends = [STOCK] if game.hinted == TURN else [to]
    if game.hinted != TURN:
        glows |= dict.fromkeys(game.table[source].last(count), gold)
    for place in ends:
        top = game.table[place].top
        if top is None:
            spots.add(place)
        else:
            glows[top] = gold
    return glows, spots
