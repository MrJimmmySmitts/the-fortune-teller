# The Fortune Teller: design

## The idea

Solitaire at a fortune teller's table: Klondike, turning one card or three, FreeCell and
Yukon.
The rules are the ones everybody knows, unchanged. What's added round them is kindness: every
deal can be won, undoing is free and goes all the way back, and once the game is only tidying
up, Finish does the tidying.

**Theme**: in the look, never in the rules' words. The suits are the standard four (hearts,
spades, diamonds, clubs), in two colours, with the usual A to K; home, column, cell and stock
are called that. The theme is in the backs, the crowned courts and the table, never the suits. Each suit's shape differs as well as its colour, so colour alone never matters.

**Art**: simple shapes, coloured only from the palette's roles (`drawing/shades.py`), so an app's
own theme draws it as well.

## Playing

- **Tap** a card and it goes where it goes best: home, then a column with cards, then an empty
  column, then a cell. A run goes with the card tapped. One with nowhere to go lights red.
- **Drag** it to choose. It goes on the pile it covers most of that takes it, or glides back. An
  ace dropped on any home finds its own.
- A second click within 0.3 seconds on the pile just moved from is a double click's other
  half, and does nothing: it would move the card underneath.
- **Undo** to the deal; **Restart** puts the deal back (and can itself be undone).
- **Hint** lights the most useful move in sight. It sees only what the player sees, so it never
  gives a face-down card away, and it isn't always the winning move.
- **Finish** takes Hint's place when nothing is face down and every card can go home by moves
  home and turning the stock.
- The clock starts at the first touch, stops when the last card is home, and a pause hides the
  table. The record is the fastest win.

## Yukon

Klondike with no stock: every card is dealt, and any face-up card moves with whatever is on it.
Its columns grow past twenty cards, so its cards are a little smaller on the wide table.

## Winnable deals

About one Klondike deal in five can't be won however well it's played, and it's no fun not
knowing which. `tools/winnable_deals.py` solves deals 1, 2, 3 and on, seeing every card, and plays
each solution through the game's own rules. The first 2,000 it can win for each game are listed
by number in `src/fortuneteller/data/`, and the game deals only from those. Solving on the
device would take seconds on a phone; a list takes none. The search gives up on hard deals, so
the lists lean a little to the kinder ones: it won 77% of Klondike 1's deals, 67% of Klondike 3's
96% of FreeCell's
and 71% of Yukon's (that one by the engine's own solver, which does any solitaire).

"Can be won" means with every card known. A player who can't see the face-down cards may still
get stuck, which is what Undo is for.

## The level

It opens card backs, and changes nothing about play, so a time means the same at any level.

| Back | Stars | Moon | Sun | Eye | Comet | Orrery |
| --- | --- | --- | --- | --- | --- | --- |
| Level | 1 | 2 | 4 | 6 | 9 | 12 |

On its own the game raises it with wins (one for level 2, two more for 3, and so on). Inside
Number Go Up it's the character's level.

## Ideas for later

Spider (its stock is dealt over the columns, which the engine can't do yet) and other solitaires (each is a description in `games.py`), the same deal for two players, a
daily deal, win streaks.
