# The Fortune Teller

Solitaire at a fortune teller's table: **Klondike**, turning one card or three,
**FreeCell** and **Yukon**. Every deal can be won. For Windows, Linux and Android; free, and
entirely offline.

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
| Changing code that should change nothing in play | `task record` before, `task record:check` after: 80 scenes, and which play or look different (`tools/scenes.py`) |
| After changing the controls, or describing another solitaire | `task design` (AlloEngine renews its parts of [docs/design.md](docs/design.md); the rest is written by hand) |
| Before every commit | `task fix`, `task check` |
| Changing how decks are shuffled or dealt | `task deals`, then `task deals:check` |
| Builds | `task build:desktop`, `task build:android` |

## Layout of `src/fortuneteller`

| Module | What it is |
| --- | --- |
| `games`, `data/` | The solitaires, described for the engine, and the deals known to be winnable |
| `teller` | The player: their level and card backs |
| `reading` | One game being played: the engine's, with the Cards button and the ending |
| `drawing/` | The look of the cards: faces, backs, colours, and the ending |
| `spec`, `embed` | The game for arcadeshell's screens, and for another app |
| `progress`, `app`, `palette` | The game standing alone: what it keeps, and its colours |
| `desktop/`, `phone/` | The Qt window and the Flet app |

Everything else about playing it is AlloEngine's, from
[alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits): mostly `cardkit`. The solvers that
list the deals are in `tools/winnable/`: quicker at these three games than the engine's, which
solves any solitaire.

## Releases

Bump `pyproject.toml` and `mobile/pyproject.toml` together, commit, then push a tag (`v0.1.0`):
the Release workflow builds every download into a draft release. The APK is signed with the
upload key in the repository's Actions secrets, or debug-signed without them: a phone
installs that, but it can't update one already there.

© 2026 AlloWorld, all rights reserved (see LICENSE).
