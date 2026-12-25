# The Fortune Teller

Solitaire at a fortune teller's table: **Klondike**, turning one card or three, and
**FreeCell**, with a tarot deck's suits. Every deal can be won. For Windows, Linux and Android;
free, and entirely offline.

Tap a card to send it where it goes, or drag it. Undo as far back as you like. Hint lights a
useful move, and Finish tidies up when that's all there is left. Your level opens new card backs.

It's also in [Number Go Up](https://github.com/MrJimmmySmitts/number-go-up), which imports it
(`fortuneteller.embed`).

## Keys

| Key | Does |
| --- | --- |
| Click, or drag | Sends a card where it goes, or where you like |
| Right-click | Sends a card home, or nowhere |
| Enter, D or ↓ | Turns the stock |
| Z or Backspace | Undo |
| H | Hint |
| F | Finish, once it can |
| Space | Pause |

## Working on it

The tasks are in `Taskfile.yml` ([taskfile.dev](https://taskfile.dev)); AGENTS.md says how the
work is done, and [docs/design.md](docs/design.md) what the game is meant to be.

| When | Task |
| --- | --- |
| Once | `task setup` |
| Changing a library too | `task setup:kits` (from alloworld-kits beside this repository) |
| Trying it | `task preview`, `task shots`, `task phone` |
| Changing code that should change nothing in play | `task record` before, `task record:check` after: 72 scenes, and which play or look different (`tools/scenes.py`) |
| Before every commit | `task fix`, `task check` |
| Changing how decks are shuffled or dealt | `task deals`, then `task deals:check` |
| Builds | `task build:desktop`, `task build:android` |

## Layout of `src/fortuneteller`

| Module | What it is |
| --- | --- |
| `places` | Where cards lie: a pile's place, every pile on the table, a move |
| `rules`, `klondike`, `freecell`, `variants` | What the solitaires share, each of them, and their names |
| `deals`, `data/` | The deals known to be winnable, by number |
| `advice` | The hint, where a tapped card goes, being stuck, and finishing |
| `teller` | The player: their level and card backs |
| `reading` | One game being played: moves, undo, taps, drags, the clock |
| `layout` | Where each pile, card and button is, wide or upright |
| `drawing/` | The suits, the cards, the backs, the table |
| `spec`, `embed` | The game for arcadeshell's screens, and for another app |
| `save`, `keeper`, `app`, `palette` | The game standing alone: its save, level, records and colours |
| `desktop/`, `phone/` | The Qt window and the Flet app |

The solvers are in `tools/winnable/`. The libraries are
[alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits)'.

## Releases

Bump `pyproject.toml` and `mobile/pyproject.toml` together, commit, then push a tag (`v0.1.0`):
the Release workflow builds every download into a draft release. The APK is signed with the
upload key in the repository's Actions secrets, or debug-signed without them.

© 2026 AlloWorld, all rights reserved (see LICENSE).
