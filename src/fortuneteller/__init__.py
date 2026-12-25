"""The Fortune Teller: Klondike and FreeCell at a fortune teller's table, every deal winnable.

Everything about playing it is AlloEngine's: the rules on a pile, dealing, dragging, hints,
finishing, the buttons, saving and levels. What's here is what makes it this game: which
solitaires (:mod:`fortuneteller.games`), who plays (:mod:`fortuneteller.teller`), the game with
its own button and ending (:mod:`fortuneteller.reading`), its look (:mod:`fortuneteller.drawing`,
:mod:`fortuneteller.palette`), how to play (:mod:`fortuneteller.spec`), and what it keeps when it
stands alone (:mod:`fortuneteller.progress`, :mod:`fortuneteller.app`).

:mod:`fortuneteller.embed` is all another app takes. Only :mod:`fortuneteller.desktop` and
:mod:`fortuneteller.phone` use a toolkit.
"""
