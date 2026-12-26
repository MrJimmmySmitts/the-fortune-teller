# Working on The Fortune Teller

For anyone, person or coding agent, changing this repository. README.md describes the
game and its layout; docs/design.md, its design (`task design` renews the parts AlloEngine
writes). The tasks are in `Taskfile.yml`.

## The project

A standalone game (the desktop with Qt, Android with Flet): four solitaires,
Klondike, FreeCell and Yukon, dealt only from deals that can be won. Free and offline-only: no accounts, servers or tracking.

- `src/fortuneteller/`: the game. Everything but `desktop/` (Qt) and `phone/` (Flet) is
  toolkit-free; `tests/test_layout.py` checks it.
- It's built from AlloEngine alone (alloworld-kits' `alloengine`, `cardkit` and the rest): the
  rules on a pile, dealing, dragging, hints, buttons, saves and levels are all the engine's. What's
  here is content (which solitaires, the deals, the art, the words) and what's this game's own.
  A mechanic it lacks is added to the engine, then used here. The kits: `pyproject.toml` asks for each by version range, and
  `requirements/libs.txt` pins the tag the game is tested on. Code general enough for another game goes there, not here:
  don't write what the kits (or a well-known library) already do.
- `task record` and `task record:check` (AlloEngine's recorder) prove a change in the code
  changed nothing in play: record before it, check after it. Add a scene for anything new.
- The deals in `src/fortuneteller/data/` are numbers, made by `task deals`: each was solved and
  its solution played through the game's own rules. A change to how a deck is shuffled
  (`cardkit.dealing`) or dealt (`games`) makes every list wrong: run `task deals` again.
- Art is simple shapes only, coloured from the palette's roles (`drawing/shades.py`).
- `mobile/`: the Android project. `mobile/src/fortuneteller` and the libraries there are copies
  made by the build: never edit them.
- A run replays exactly from its seed and inputs: everything moves in arcadekit's fixed
  steps. Keep it so (`random` is fine here, from the game's own; it's a game).

## Standards (as alloworld-kits and Number Go Up)

- **One module per concern**, under about 400 lines.
- **Style**: PEP 8 at 99 columns, Google-style docstrings on every public module, class
  and function. Run `task fix`, then `task check` before every commit: lint, types (the
  tests too), dead code (vulture, with a checked allow-list), dependencies, bandit, and
  the tests with coverage (at least 90%).
- **Suppressions say why**: `# noqa: N802 - Qt's name`.
- **Data from outside is hostile until checked**: the save file is read through
  AlloEngine's keeper, which refuses anything of another shape or size; test it with
  something hostile.
- **No secrets in the repository**: signing keys and passwords stay in Actions secrets.
- **Tests** for every change, at the level where it can break: the games, the deals,
  the save, the drawing, the desktop window (Qt offscreen) and the phone
  screen (a stand-in page).
- **Versions** have three parts, [Full Release].[Major Update].[Minor Update] (`0.12.3`),
  and never a fourth. Full Release stays 0 until the game is finished: 1.0.0 is the
  final version. A feature release (something new to play) bumps the Major Update and
  resets the Minor (`0.12.3` to `0.13.0`); fixes, tuning and small changes bump the Minor
  Update (`0.12.3` to `0.12.4`). Each part goes up to 99. A release bumps `pyproject.toml` and
  `mobile/pyproject.toml` together; push the tag only when asked.

## Playtesting

The tests prove the rules; only playing proves the feel. Each stage of the build order
(docs/design.md) ends with a playtest.

**When**

1. **While building** (the coding agent): the automated tests, at the level where it can
   break, and a rendered frame of anything new on screen. These gate every commit.
2. **Before merging the kits pull request**, only if the feel decides the design (a
   movement, a new enemy): play the uncommitted game against the kits branch.
3. **After each stage lands** (pushed, CI green): the stage's playtest, before its
   checkpoint is ticked and before the next stage starts. Tuning from it is a small
   follow-up commit, not a new stage.
4. **On a real phone** when a stage adds a control, a piece of the HUD or a screen: an
   APK built and installed, never released.

**How**

| What | Command |
| --- | --- |
| The desktop game, a throwaway save in `.preview/` | `task preview` |
| The phone's screen, in a window | `task phone` |
| A real phone | `task build:android`, then install the APK |
| Against an unreleased kits branch | `task setup:kits KITS=<path to that alloworld-kits checkout>`; afterwards `task setup` puts the pinned tag back |
| A fresh start | delete `.preview/` |

**What**

Every playtest covers:

- **The new thing** does what the help text says, by mouse, by keys and by finger.
- **The numbers**: too strong, too weak, too slow? Name the constant to change (they sit
  at the top of their module, such as `reading.py`) and a guess at the new value.
- **The HUD** reads at a glance, and the help text matches.
- **Nothing else broke**: a tap and a drag, one turned back, the stock right round, Undo to
  the deal, Restart, a hint, Finish, winning, and each game.
- **The save**: a win counts towards the level, the game and the card back picked are
  remembered, and the records show the time.

Notes from a playtest go back to the coding agent as they are ("the glide feels slow");
it changes the named numbers, re-runs `task check` and pushes.

## Commits

One sensible commit per piece of work: a short summary line, then what changed and why.
Write the message to a file and use `git commit -F <file>` (on Windows, never a
PowerShell here-string or a pipe). Asking for a commit includes pushing it.
