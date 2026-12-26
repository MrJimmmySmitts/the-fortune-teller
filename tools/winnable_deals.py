"""Find deals that can be won: ``python tools/winnable_deals.py [each] [seconds]`` (``task deals``).

For each game it solves deals 1, 2, 3... and keeps the first ``each`` (2,000) it can win,
playing every solution through the game's own rules before it counts, and writes their
numbers to ``src/fortuneteller/data/<game>.txt``. One process a core but two, and it stops
within ``seconds`` (300) a game, keeping what it has. ``--check`` instead solves a spread of the
deals already listed and fails if any can't be won.
"""

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

from cardkit.solitaire import Round  # noqa: E402
from cardkit.solving import solve  # noqa: E402

from fortuneteller.games import GAMES  # noqa: E402
from winnable import freecell, klondike  # noqa: E402

DATA = ROOT / "src" / "fortuneteller" / "data"
CHUNK = 16


def solution(variant, number):
    """Return moves that win deal ``number``, played through the game's rules (or ``None``)."""
    game = GAMES[variant].solitaire
    play = Round(game, game.deal(number))
    if variant == "freecell":
        moves = freecell.solve(play.now)
    elif game.stock is not None:
        moves = klondike.solve(play.now, game.stock.draw)
    else:
        moves = solve(game, play.now)  # (the engine's, for any other)
    if moves is None:
        return None
    for move in moves:
        if not play.do(move):
            raise SystemExit(
                f"{variant} {number}: the solver made a move the game refuses: {move}"
            )
    if not game.won(play.now):
        raise SystemExit(f"{variant} {number}: the solver's moves don't win")
    return moves


def winnable(job):
    """Return the deals in a chunk that can be won."""
    variant, numbers = job
    return [number for number in numbers if solution(variant, number) is not None]


def find(pool, variant, each, seconds):
    """Return the first ``each`` winnable deals (fewer, if time runs out)."""
    began, found, at, waiting = time.monotonic(), [], 1, []
    while len(found) < each and time.monotonic() - began < seconds:
        while len(waiting) < 2 * pool._max_workers:
            waiting.append(pool.submit(winnable, (variant, range(at, at + CHUNK))))
            at += CHUNK
        found += waiting.pop(0).result()
    tried = at - 1 - CHUNK * len(waiting)
    for job in waiting:
        job.cancel()
    print(f"{variant}: {len(found)} of {tried} deals won, {time.monotonic() - began:.0f} s")
    return found[:each]


def main(arguments):
    workers = max((os.cpu_count() or 4) - 2, 1)
    with ProcessPoolExecutor(workers) as pool:
        if "--check" in arguments:
            for variant in GAMES:
                numbers = [int(n) for n in (DATA / f"{variant}.txt").read_text().split()]
                some = numbers[:: max(len(numbers) // 100, 1)]
                bad = [n for n, moves in zip(some, pool.map(solution, [variant] * len(some), some))
                       if moves is None]  # fmt: skip
                print(f"{variant}: {len(some) - len(bad)} of {len(some)} won")
                if bad:
                    return 1
            return 0
        numbers = [int(argument) for argument in arguments]
        each, seconds = (*numbers, 2000, 300)[:2] if len(numbers) != 1 else (numbers[0], 300)
        DATA.mkdir(exist_ok=True)
        for variant in GAMES:
            found = find(pool, variant, each, seconds)
            lines = [" ".join(map(str, found[n : n + 15])) for n in range(0, len(found), 15)]
            (DATA / f"{variant}.txt").write_text("\n".join(lines) + "\n", "utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
