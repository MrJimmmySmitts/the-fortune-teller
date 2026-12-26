"""The Fortune Teller as an app of its own: arcadeshell's :class:`~arcadeshell.app.App`.

The window lays the table out wide (:data:`~fortuneteller.spec.SPEC`); the phone stands it
upright (:data:`PHONE_APP`, the same app with :data:`~fortuneteller.spec.PHONE`).
"""

from __future__ import annotations

from dataclasses import replace

from alloengine.alone import alone

from fortuneteller.palette import DARK, LIGHT
from fortuneteller.progress import PROGRESSION
from fortuneteller.spec import PHONE, SPEC

APP = replace(
    alone(SPEC, LIGHT, DARK, size=(1280, 800), progression=PROGRESSION),
    records_tip="Each game's fastest win, and how many were won",
    back_tip="Leave the table (Esc)",
)
"""The Fortune Teller, standing alone on the desktop."""
PHONE_APP = replace(APP, spec=PHONE)
"""The same on the phone, the table upright."""
