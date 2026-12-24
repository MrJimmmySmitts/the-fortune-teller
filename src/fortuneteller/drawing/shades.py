"""The colours everything is drawn in, from the theme's own (no toolkit, and never a number).

Every colour here is one of the palette's, or two of them mixed, so the game draws as well
in an app's own theme as in its own.
"""

from __future__ import annotations

from cardkit.cards import Card
from sketchkit.palette import Palette, mix

from fortuneteller.teller import COMET, EYE, MOON, ORRERY, SUN

RED_TO_TEXT = 0.32  # how far red goes toward the text's colour, to read on a card


def face(colours: Palette) -> str:
    """Return a card's face: a little warmer than the theme's raised things."""
    return mix(colours.raised, colours.amber, 0.06)


def edge(colours: Palette) -> str:
    """Return a card's edge, which tells it from the one under it."""
    return mix(colours.border, colours.text, 0.35)


def ink(card: Card, colours: Palette) -> str:
    """Return what ``card`` is printed in: red, or the theme's text for black."""
    return mix(colours.red, colours.text, RED_TO_TEXT) if card.red else colours.text


def robe(colours: Palette) -> str:
    """Return the panel behind a court card's mark."""
    return mix(face(colours), colours.amber, 0.22)


def cloth(colours: Palette) -> str:
    """Return the table's cloth."""
    return mix(colours.surface, colours.primary, 0.07)


def spot(colours: Palette) -> str:
    """Return the edge and mark of an empty place for cards."""
    return mix(cloth(colours), colours.text, 0.32)


def back(key: str, colours: Palette) -> str:
    """Return the colour of the card back ``key``: deep, for the gilt to show on."""
    tints = {
        MOON.key: mix(colours.purple, colours.green, 0.45),
        SUN.key: mix(colours.red, colours.amber, 0.4),
        EYE.key: colours.green,
        COMET.key: mix(colours.purple, colours.red, 0.5),
        ORRERY.key: colours.muted,
    }
    return mix(tints.get(key, colours.primary), _by_light(colours)[0], 0.35)


def gilt(colours: Palette) -> str:
    """Return what a card back is patterned in: pale gold."""
    return mix(colours.amber, _by_light(colours)[1], 0.55)


def _by_light(colours: Palette) -> tuple[str, str]:
    """Return the darker, then the lighter, of the theme's page and its text."""
    darker, lighter = sorted((colours.bg, colours.text), key=_light)
    return darker, lighter


def _light(colour: str) -> float:
    red, green, blue = (int(colour[at : at + 2], 16) for at in (1, 3, 5))
    return red * 0.3 + green * 0.59 + blue * 0.11
