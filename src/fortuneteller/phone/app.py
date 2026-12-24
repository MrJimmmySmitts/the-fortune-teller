"""The game on the phone: arcadeshell's app, from :data:`~fortuneteller.app.PHONE_APP`."""

from __future__ import annotations

import flet as ft
from arcadeshell.flet.app import Phone, build

from fortuneteller.app import PHONE_APP


def main(page: ft.Page) -> Phone:
    """Put the game on ``page``, upright."""
    return build(page, PHONE_APP)
