"""Best-first search from a deal to a win, for the solvers."""

import heapq
from itertools import count


def search(start, key, worth, steps, won, most):
    """Return the moves from ``start`` to a win, or ``None`` if ``most`` states held none.

    ``key(state)`` is what makes two states the same, ``worth(state)`` how far from won it
    looks (lower is nearer), and ``steps(state)`` yields (moves made, the state after).
    """
    order = count()
    nodes = [(None, ())]
    heap = [(worth(start), next(order), start, 0)]
    seen = {key(start)}
    looked = 0
    while heap and looked < most:
        _worth, _order, state, node = heapq.heappop(heap)
        looked += 1
        for moves, after in steps(state):
            known = key(after)
            if known in seen:
                continue
            seen.add(known)
            nodes.append((node, moves))
            if won(after):
                return _path(nodes)
            heapq.heappush(heap, (worth(after), -next(order), after, len(nodes) - 1))
    return None


def _path(nodes):
    made, node = [], len(nodes) - 1
    while node is not None:
        parent, moves = nodes[node]
        made[:0] = moves
        node = parent
    return made
