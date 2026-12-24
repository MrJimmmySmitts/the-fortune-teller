"""The Fortune Teller: Klondike and FreeCell at a fortune teller's table, every deal winnable.

The rules are plain and toolkit-free: where cards lie (:mod:`fortuneteller.places`), what
the solitaires share (:mod:`fortuneteller.rules`), each of them
(:mod:`fortuneteller.klondike`, :mod:`fortuneteller.freecell`, by name in
:mod:`fortuneteller.variants`), the deals known to be winnable
(:mod:`fortuneteller.deals`), and what's worth doing next (:mod:`fortuneteller.advice`).
The game is an ``arcadekit`` one (:mod:`fortuneteller.reading`), laid out by
:mod:`fortuneteller.layout`, drawn in simple shapes (:mod:`fortuneteller.drawing`), kept with
``savekit`` (:mod:`fortuneteller.save`, :mod:`fortuneteller.keeper`), and shown in
``arcadeshell``'s window and phone app (:mod:`fortuneteller.app`);
:mod:`fortuneteller.embed` is all another app takes. Only :mod:`fortuneteller.desktop`
and :mod:`fortuneteller.phone` use a toolkit.
"""
