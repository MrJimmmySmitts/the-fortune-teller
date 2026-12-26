# The Fortune Teller

Solitaire at a fortune teller's table: Klondike, FreeCell and Yukon, and every deal can be won.

## What it is

Solitaire by the rules everybody knows, unchanged. What's added round them is kindness: every deal
can be won, undoing is free and goes all the way back, and once only tidying up is left, Finish does
the tidying. Built 24 December 2026.

It's free and offline: no accounts, servers or tracking. It runs on Windows, Linux and Android,
and inside Number Go Up as one of its Side Quests.

## The world

A fortune teller's table, and you're the teller. There's no story beyond that. The theme is in the
look, never in the rules' words: home, column, cell and stock are called that, and the suits are the
standard four.

## How it plays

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

<!-- engine: controls -->
### Controls

- Click a card to send it where it goes, or drag it
- Right-click sends it home
- Click the stock (or D) to turn it
- Z undoes, H hints, F finishes
- Columns build down in turns of red and black, homes up from the ace

| Control | Keys |
| --- | --- |
| Action | Enter |
| Down | Down, D |
| Alt | Z, Backspace |
| Use | H |
| Boost | F |
| Pause | Space |

Variants: Klondike 1, Klondike 3, FreeCell, Yukon.
<!-- engine: end -->

## What's in it

### The solitaires

| Game | What's its own |
| --- | --- |
| Klondike 1 | The stock turns one card at a time, as many times round as you like |
| Klondike 3 | The stock turns three |
| FreeCell | Every card is face up, and four cells hold a card each. Any card goes on an empty column |
| Yukon | No stock: every card is dealt, and any face-up card moves with whatever is on it |

In all of them, columns build down in turns of red and black, and homes up from the ace. Only a king
starts an empty column, except in FreeCell. Yukon's columns grow past twenty cards, so its cards are
a little smaller on the wide table.

### Winnable deals

About one Klondike deal in five can't be won however well it's played, and it's no fun not
knowing which. `tools/winnable_deals.py` solves deals 1, 2, 3 and on, seeing every card, and plays
each solution through the game's own rules. The first 2,000 it can win for each game are listed
by number in `src/fortuneteller/data/`, and the game deals only from those. Solving on the
device would take seconds on a phone; a list takes none.

The search gives up on hard deals, so the lists lean a little to the kinder ones: it won 77% of
Klondike 1's deals, 67% of Klondike 3's, 96% of FreeCell's and 71% of Yukon's (that one by the
engine's own solver, which does any solitaire).

"Can be won" means with every card known. A player who can't see the face-down cards may still
get stuck, which is what Undo is for.

### The level and the card backs

The level opens card backs and changes nothing about play, so a time means the same at any level.

| Back | Stars | Moon | Sun | Eye | Comet | Orrery |
| --- | --- | --- | --- | --- | --- | --- |
| Level | 1 | 2 | 4 | 6 | 9 | 12 |

On its own the game raises it with wins (one for level 2, two more for 3, and so on). Inside
Number Go Up it's the character's level.

## What it's made of

<!-- engine: roles -->
### Entity: what's there

None of its own.

### Behaviour: where they go next

None of its own.

### Action: what's done

None of its own.

### Effect: what's on someone for a while

None of its own.

### Rule: what's in force, told of each moment

The engine's own: `Builds`, `Closed`, `Holds`, `Lifts`, `LiftsRun`, `OneByOne`, `Starts`.

### Piece: what's on the screen

The engine's own: `Button`, `Chooser`.
<!-- engine: end -->

Nearly all of it is the engine's own: the table and its rules, the hints, the gliding and dragging,
the buttons, the save and the levels. The game describes its solitaires (`games.py`) and brings its
words, its look and its deals.

## How it looks and sounds

Simple shapes, coloured only from the palette's roles (`drawing/shades.py`), so an app's own theme
draws it as well. The theme is in the backs, the crowned courts and the table. The suits are hearts,
spades, diamonds and clubs in two colours, with the usual A to K; each differs in shape as well as
colour, so colour alone never matters. There's no sound.

The computer lays the table out wide, its buttons down the side; the phone upright, its buttons along
the bottom.

## What was decided

- **Every deal can be won**, from lists worked out beforehand.
- **Undo is free**, and costs nothing in the records.
- **Hint never gives a hidden card away.**
- **A level opens card backs only**, so it never makes a game easier.
- **The standard four suits** (December 2026). They were a tarot deck's at first: cups, swords, coins
  and wands. Those were confusing to play with, so the theme stays off the suits.
- **Made of the engine alone** (December 2026). A solitaire is a description the engine plays, not
  code of its own. Yukon was the test: it's a few lines and a list of deals.

## Where it stands

All four games play, on the computer and the phone. Version 0.2.0 adds Yukon and the standard suits,
and plays the first three as 0.1.0 did. Inside Number Go Up it's still 0.1.0.

<!-- engine: kits -->
Made with: AlloEngine, arcadekit, sketchkit, hudkit, arcadeshell, recordkit, cardkit.
<!-- engine: end -->

## What's next

- More solitaires. Spider needs something new of the engine first: its stock is dealt over the
  columns.
- Undecided: a daily deal, the same deal for two players, and win streaks.
