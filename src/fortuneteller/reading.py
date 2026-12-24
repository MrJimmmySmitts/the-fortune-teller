"""One game at the table: a :class:`Reading`, on arcadekit's fixed steps (no toolkit).

The cards are dealt from a winnable deal the seed picks. The player taps a card to send it
where it goes, or drags it where they like; the stock turns at a tap. Every table since the
deal is kept, so undoing goes all the way back. Once the rest is only taking cards home,
Finish does it. The clock starts at the first move, and the game ends when the last card
is home and at rest.

Cards glide from where they were to where they are (:attr:`Reading.glides`): only the
drawing's concern, the move itself is already made, so nobody waits for one.
"""

from __future__ import annotations

from typing import NamedTuple

from arcadekit.core import ArcadeGame, Control, steps
from arcadekit.vector import Vec
from cardkit.cards import Card
from cardkit.dealing import shuffled

from fortuneteller import advice
from fortuneteller.deals import deal_number
from fortuneteller.layout import Button, layout_for
from fortuneteller.places import STOCK, TURN, Kind, Move, Place, Table, home_of
from fortuneteller.teller import Teller, after
from fortuneteller.variants import RULES, known

GLIDE = steps(0.14)  # how long a card takes to glide to its place
HINT = steps(2.5)  # how long a hint stays lit
REFUSED = steps(0.4)  # and cards that were tapped and can't go anywhere
FINISH_EVERY = steps(0.05)  # between cards going home by themselves
DOUBLE = steps(0.3)  # a second tap this soon on a pile just moved from is the same tap


class Carried(NamedTuple):
    """Cards being dragged: where from, how many, and where on the first they're held."""

    source: Place
    size: int
    held_at: Vec


class Reading(ArcadeGame):
    """One deal of one solitaire."""

    def __init__(
        self, seed: int, variant: str = "", teller: Teller | None = None, *, upright: bool = False
    ) -> None:
        """Deal ``variant`` for ``teller``, laid out wide or ``upright``."""
        super().__init__(seed)
        self.variant = known(variant)
        self.rules = RULES[self.variant]
        self.teller = teller or Teller()
        self.back = self.teller.picked
        self.deal = deal_number(self.variant, seed)
        self.layout = layout_for(self.rules.columns, self.rules.cells, upright=upright)
        self.width, self.height = self.layout.width, self.layout.height
        self.table = self.rules.deal(shuffled(self.deal))
        self.past: list[Table] = []
        self.moved = 0  # moves made, undoing not counted
        self.carried: Carried | None = None
        self.hinted: Move | None = None
        self.no_hint = False  # a hint was asked for, and there was none
        self.glides: dict[Card, tuple[Vec, int]] = {}  # where each set off from, and when
        self.finish: list[Move] | None = advice.ending(self.rules, self.table)
        self.finishing = False
        self.stuck = False
        self.changes = 0  # counts everything that changes how it looks
        self.refused: tuple[Card, ...] = ()  # just tapped, with nowhere to go
        self._hint_until = 0
        self._refused_until = 0
        self._tapped: tuple[Place, int] | None = None  # the pile a tap last moved from, and when

    # ----- moves -----

    def make(self, move: Move) -> bool:
        """Make ``move`` if it's allowed; return whether it was."""
        if self.over or not self.rules.allows(self.table, move):
            return False
        self.start()
        self.past.append(self.table)
        self._show(self.rules.made(self.table, move))
        self.moved += 1
        return True

    def undo(self) -> None:
        """Take the last move back."""
        if self.past and not self.over and not self.finishing:
            self._show(self.past.pop())

    def restart(self) -> None:
        """Put the cards back as they were dealt (which can be undone, like a move)."""
        if self.past and not self.over and not self.finishing:
            dealt = self.past[0]
            if dealt != self.table:
                self.past.append(self.table)
                self._show(dealt)

    def _show(self, table: Table) -> None:
        """Change to ``table``: its cards glide there, and what can be done is worked out anew."""
        before = self.where()
        self.table = table
        self.score = table.home
        self.carried = None
        self.refused = ()
        self._clear_hint()
        now = self.where()
        self.glides = {
            card: (at, self.ticks) for card, at in before.items() if (now[card] - at).length > 0.01
        }
        if not self.finishing:
            self.finish = advice.ending(self.rules, table)
            self.stuck = advice.stuck(self.rules, table)
        self.changes += 1

    def ask_hint(self) -> None:
        """Light a move worth making for a moment (or say there's none)."""
        if self.over or self.finishing:
            return
        self.start()  # (the hint's time is the game's)
        self.hinted = advice.hint(self.rules, self.table)
        self.no_hint = self.hinted is None
        self._hint_until = self.ticks + HINT
        self.changes += 1

    def _clear_hint(self) -> None:
        self.hinted, self.no_hint = None, False

    def finish_up(self) -> None:
        """Take every card home, one after another, if that's all that's left to do."""
        if self.finish and not self.over:
            self.start()
            self.finishing = True
            self._clear_hint()
            self.changes += 1

    def change_back(self) -> None:
        """Turn to the next card back the teller has, and keep it."""
        picked = after(self.teller, self.back)
        if picked is not self.back:
            self.back = picked
            self.teller.keep(picked.key)
            self.changes += 1

    # ----- time -----

    def update(self) -> None:
        """Let the glides land, a hint fade, and Finish take its next card home."""
        landed = [card for card, (_at, when) in self.glides.items() if self.ticks - when >= GLIDE]
        for card in landed:
            del self.glides[card]
            self.changes += 1
        if (self.hinted or self.no_hint) and self.ticks >= self._hint_until:
            self._clear_hint()
            self.changes += 1
        if self.refused and self.ticks >= self._refused_until:
            self.refused = ()
            self.changes += 1
        if self.finishing and self.finish and self.ticks % FINISH_EVERY == 0:
            self.make(self.finish.pop(0))
        if not self.glides and self.rules.won(self.table):
            self.won = True
            self.end()

    # ----- where the cards are -----

    def where(self) -> dict[Card, Vec]:
        """Return each card's top left corner, as it's seen now: at rest, carried or gliding."""
        found: dict[Card, Vec] = {}
        for place in self.table.piles:
            corners = self.layout.corners(self.table, place)
            found.update(zip(self.table[place].cards, corners, strict=True))
        for card, (start, when) in self.glides.items():
            gone = min((self.ticks - when) / GLIDE, 1.0)
            eased = 1 - (1 - gone) ** 3
            found[card] = start + (found[card] - start) * eased
        if self.carried is not None and self.pointer is not None:
            cards = self.carried_cards()
            shift = self.pointer - self.carried.held_at - found[cards[0]]
            for card in cards:
                found[card] += shift
        return found

    def carried_cards(self) -> tuple[Card, ...]:
        """Return the cards being dragged."""
        if self.carried is None:
            return ()
        return self.table[self.carried.source].last(self.carried.size)

    def under(self, x: float, y: float) -> tuple[Place, int, Vec] | None:
        """Return the pile at (``x``, ``y``), how many of its cards from there up, and where.

        An empty pile counts none of them. (``None``: the bare table.)
        """
        for place, spot in self.layout.spots.items():
            corners = self.layout.corners(self.table, place)
            for number in range(len(corners) - 1, -1, -1):
                if self.layout.box(corners[number]).holds(x, y):
                    return place, len(corners) - number, corners[number]
            if self.layout.box(spot).holds(x, y):
                return place, 0, spot
        return None

    # ----- the player -----

    def pointed(self, x: float, y: float, *, alt: bool) -> None:
        """Press a button, turn the stock, or send the card there where it goes."""
        if self.finishing:
            return
        for button, box in self.layout.buttons.items():
            if box.holds(x, y):
                self.push(button)
                return
        found = self.under(x, y)
        if found is None:
            return
        place, count, _corner = found
        if place == STOCK:
            self.make(TURN)
        elif count and not self._same_tap(place):
            self._send(place, count, home=alt)

    def push(self, button: Button) -> None:
        """Do what ``button`` does (Hint's is Finish's once it can be)."""
        if button is Button.UNDO:
            self.undo()
        elif button is Button.RESTART:
            self.restart()
        elif button is Button.BACKS:
            self.change_back()
        elif self.finish:
            self.finish_up()
        else:
            self.ask_hint()

    def _same_tap(self, place: Place) -> bool:
        """Return whether a tap on ``place`` is the second half of a double click.

        The first half already sent its card, so the second would send the one under it.
        """
        return self._tapped is not None and self._tapped[0] == place and (
            self.ticks - self._tapped[1] < DOUBLE
        )  # fmt: skip

    def _send(self, place: Place, count: int, *, home: bool) -> None:
        """Send ``count`` cards from ``place`` where they go best (``home``: only home)."""
        move = None
        if place.kind is not Kind.HOME and count <= self.rules.run(self.table, place):
            move = advice.best_place(self.rules, self.table, place, count)
        if move is not None and (not home or move.to.kind is Kind.HOME) and self.make(move):
            self._tapped = place, self.ticks
        elif place.kind is not Kind.HOME:
            self.start()  # (the refusal's time is the game's)
            self.refused = self.table[place].last(count)[: self.rules.run(self.table, place) or 1]
            self._refused_until = self.ticks + REFUSED
            self.changes += 1

    def grabbed(self, x: float, y: float) -> None:
        """Pick up the cards at (``x``, ``y``), if they lift."""
        found = None if self.finishing else self.under(x, y)
        if found is None:
            return
        place, count, corner = found
        if not 1 <= count <= self.rules.run(self.table, place):
            return
        self.start()  # (so what's let go can glide back)
        self._clear_hint()
        self.glides.clear()
        self.carried = Carried(place, count, Vec(x, y) - corner)
        self.changes += 1

    def aimed(self, x: float, y: float) -> None:
        """Carry the cards along."""
        del x, y
        if self.carried is not None:
            self.changes += 1

    def dropped(self, x: float, y: float) -> None:
        """Put the cards down on the pile they cover most of that takes them, or back."""
        del x, y
        if self.carried is None:
            return
        at = self.layout.box(self.where()[self.carried_cards()[0]])
        source, count, _held = self.carried
        best, most = None, 0.0
        for place in self.layout.spots:
            shared = at.shared(self.layout.reach(self.table, place))
            move = Move(source, count, self._meant(place))
            if shared > most and self.rules.allows(self.table, move):
                best, most = move, shared
        if best is None or not self.make(best):
            self.lost()

    def _meant(self, place: Place) -> Place:
        """Return the pile meant by dropping on ``place``: on any home, the card's own."""
        cards = self.carried_cards()
        if place.kind is not Kind.HOME or len(cards) != 1:
            return place
        return home_of(cards[0].suit)

    def lost(self) -> None:
        """Let the cards go: they glide back where they were."""
        if self.carried is None:
            return
        cards, at = self.carried_cards(), self.where()
        self.carried = None
        self.glides = {card: (at[card], self.ticks) for card in cards}
        self.changes += 1

    def pressed(self, control: Control) -> None:
        """Play by the keys: turn the stock, undo, a hint, finish."""
        if control in {Control.ACTION, Control.DOWN}:
            if not self.finishing:
                self.make(TURN)
        elif control is Control.ALT:
            self.undo()
        elif control is Control.USE:
            self.ask_hint()
        elif control is Control.BOOST:
            self.finish_up()
