"""The deals the game gives out: only ones that have been won (no toolkit).

``tools/winnable_deals.py`` solves deals by number, plays each solution through the
game's own rules, and lists the numbers in ``data/``. A deal is its number
(:func:`cardkit.dealing.shuffled`), so the lists are small, and looking one up is as quick
on a phone.
"""

from __future__ import annotations

from functools import cache
from importlib import resources


@cache
def winnable(variant: str) -> tuple[int, ...]:
    """Return the numbers of the deals known to be winnable in ``variant``."""
    listed = resources.files("fortuneteller.data").joinpath(f"{variant}.txt")
    return tuple(int(number) for number in listed.read_text("utf-8").split())


def deal_number(variant: str, seed: int) -> int:
    """Return the deal ``seed`` picks from ``variant``'s winnable ones."""
    deals = winnable(variant)
    return deals[seed % len(deals)]
