"""A sketch that notes what's drawn, for the drawing's tests."""

from __future__ import annotations

from typing import Any

from fortuneteller.palette import DARK


class Recorder:
    """Notes each call: (what, its arguments)."""

    def __init__(self) -> None:
        self.colours = DARK
        self.calls: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []

    def __getattr__(self, name: str) -> Any:
        if name in {"pixels", "points"}:
            return lambda units: units * 10
        return lambda *args, **kwargs: self.calls.append((name, args, kwargs))

    def kinds(self) -> list[str]:
        """Return what was drawn, in order."""
        return [name for name, _args, _kwargs in self.calls]

    def words(self) -> list[str]:
        """Return what was written, in order."""
        return [str(args[2]) for name, args, _kwargs in self.calls if name == "text"]
