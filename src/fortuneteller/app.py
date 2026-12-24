"""The Fortune Teller as an app of its own: arcadeshell's :class:`~arcadeshell.app.App`.

The window lays the table out wide (:data:`~fortuneteller.spec.SPEC`); the phone stands it
upright (:data:`PHONE_APP`, the same app with :data:`~fortuneteller.spec.PHONE`).
"""

from __future__ import annotations

from dataclasses import replace

from arcadeshell.app import App

from fortuneteller.keeper import Keeper, level_text, record_lines
from fortuneteller.palette import DARK, LIGHT
from fortuneteller.save import NAME, save_dir
from fortuneteller.spec import PHONE, SPEC

APP: App[Keeper] = App(
    title="The Fortune Teller",
    name="fortuneteller",
    spec=SPEC,
    light=LIGHT,
    dark=DARK,
    make_host=Keeper,
    save_path=lambda: save_dir() / NAME,
    level_text=level_text,
    record_lines=record_lines,
    records_tip="Each game's fastest win, and how many were won",
    size=(1280, 800),
    back_tip="Leave the table (Esc)",
)
"""The Fortune Teller, standing alone on the desktop."""
PHONE_APP: App[Keeper] = replace(APP, spec=PHONE)
"""The same on the phone, the table upright."""
