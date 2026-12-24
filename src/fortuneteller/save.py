"""The game's save: deals won, the records, and the card back picked (no toolkit).

It's a small JSON file on the device, kept with savekit: written whole each time, and
checked before it's used. A file too big, not JSON, of another shape or with a number out
of range is refused, put aside as ``save.json.damaged`` (so nothing is lost), and the
teller starts afresh. Where it's kept: :func:`save_dir`.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from recordkit.book import RecordBook
from recordkit.ranking import Ranking
from savekit import check, jsonfile, place
from savekit.check import DamagedError

from fortuneteller.teller import BACKS, STARS
from fortuneteller.variants import KLONDIKE, RULES

VERSION = 1
NAME = "save.json"
MOST_BYTES = 64 * 1024  # a save is a few hundred bytes
MOST_NUMBER = 10**12  # far beyond any count
VARIANT_KEYS = tuple(RULES)
BACK_KEYS = tuple(back.key for back in BACKS)
RANKING = Ranking.FASTEST
"""How the records rank: by the fastest win."""


@dataclass
class Save:
    """Everything the game keeps between games; wins by game (its variant)."""

    variant: str = KLONDIKE  # the game last picked
    back: str = STARS.key
    records: RecordBook = field(default_factory=RecordBook)  # a top 10 of wins by game
    won: dict[str, int] = field(default_factory=dict)

    @property
    def wins(self) -> int:
        """Return the deals won, all told."""
        return sum(self.won.values())

    def to_dict(self) -> dict[str, Any]:
        """Return the save as JSON can hold it."""
        return {
            "version": VERSION,
            "variant": self.variant,
            "back": self.back,
            "records": self.records.to_dict(),
            "won": dict(self.won),
        }

    @classmethod
    def from_dict(cls, data: object) -> Save:
        """Return the save ``data`` holds, checked.

        Raises:
            DamagedError: if it isn't a save of this version, with numbers in range.
        """
        if not isinstance(data, dict):
            raise DamagedError("not a save")
        if data.get("version") != VERSION:
            raise DamagedError(f"version {data.get('version')!r}, not {VERSION}")
        records = RecordBook.from_dict(data.get("records", {}))
        won = check.counts(data, "won", len(VARIANT_KEYS), MOST_NUMBER)
        for key in (*records.boards, *won):
            check.choice(key, "game", VARIANT_KEYS)
        return cls(
            variant=check.choice(data.get("variant", KLONDIKE), "game", VARIANT_KEYS),
            back=check.choice(data.get("back", STARS.key), "card back", BACK_KEYS),
            records=records,
            won=won,
        )


def load(path: Path) -> tuple[Save, str]:
    """Return the save at ``path``, and ``""``; or, if it's damaged, a new one and why.

    A damaged save is moved aside (``save.json.damaged``), never deleted.
    """
    save, why = jsonfile.load(path, Save.from_dict, Save, MOST_BYTES)
    if why:
        return save, f"The save was damaged ({why}), so you start afresh."
    return save, ""


def store(path: Path, save: Save) -> None:
    """Write ``save`` to ``path`` whole (making its folder if needed)."""
    jsonfile.write(path, save.to_dict())


def save_dir(environ: Mapping[str, str] | None = None, platform: str = sys.platform) -> Path:
    """Return the folder the save is kept in on this device.

    ``FORTUNETELLER_HOME`` wins (for trying the game out with a throwaway save); then the
    phone's app storage; then ``%APPDATA%/TheFortuneTeller`` on Windows, or
    ``$XDG_DATA_HOME/fortuneteller`` elsewhere (:func:`savekit.place.save_dir`).
    """
    return place.save_dir(
        "FORTUNETELLER_HOME", "TheFortuneTeller", "fortuneteller", environ, platform
    )
