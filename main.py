"""Exact minimum set cover.

Input format (all integers, whitespace separated):
    T
    For each of the T cases:
        n m
        followed by m sets, each given as:  k e1 e2 ... ek
        where elements are numbered from 0 to n - 1.

Output: one line per case, the size of a smallest collection of the
given sets whose union is the whole universe {0, ..., n - 1},
or -1 when the sets cannot cover the universe.

Method: branch and bound over bitmasks.
  * Duplicate and dominated sets are removed (a set contained in
    another one is never needed in a minimum cover).
  * A greedy cover gives an initial upper bound.
  * Search branches on the uncovered element that is contained in
    the fewest sets, trying the sets that cover the most new
    elements first, and prunes with two lower bounds:
      - counting: even the largest set adds at most `max_size` new
        elements, so at least ceil(remaining / max_size) more sets
        are needed;
      - packing: uncovered elements that pairwise share no set each
        need a distinct set, so a maximal such packing also bounds
        the number of additional sets from below.
  * Covered states already reached with no more sets are memoised
    and never searched again.
"""

import sys

sys.setrecursionlimit(100000)

# int.bit_count() exists on Python 3.10+; fall back gracefully.
try:
    (1).bit_count()
    _popcount = int.bit_count
except AttributeError:  # pragma: no cover - old interpreters
    def _popcount(x):
        return bin(x).count("1")


def _remove_dominated(masks):
    """Keep only maximal masks: drop any mask contained in another."""
    # Largest first, so a mask only needs checking against kept ones.
    masks = sorted(set(masks), key=_popcount, reverse=True)
    kept = []
    for mask in masks:
        if not any(mask | other == other for other in kept):
            kept.append(mask)
    return kept


def _greedy_upper_bound(full, masks):
    """Size of a greedy cover (a valid upper bound on the optimum)."""
    covered = 0
    chosen = 0
    while covered != full:
        best = max(masks, key=lambda m: _popcount(m & ~covered))
        covered |= best
        chosen += 1
    return chosen


def solve_one(universe_size, masks):
    """Return the minimum number of masks covering the universe, or -1."""
    if universe_size == 0:
        return 0
    full = (1 << universe_size) - 1
    # Ignore empty sets and bits outside the universe.
    masks = [m & full for m in masks if m & full]

    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1

    masks = _remove_dominated(masks)
    max_size = _popcount(masks[0])  # masks are sorted largest first
    best = [_greedy_upper_bound(full, masks)]

    # Index sets by the elements they contain, for branching.
    by_element = [[] for _ in range(universe_size)]
    for mask in masks:
        rest = mask
        while rest:
            bit = rest & -rest
            by_element[bit.bit_length() - 1].append(mask)
            rest ^= bit

    # neighbours[e] = every element sharing at least one set with e.
    neighbours = []
    for opts in by_element:
        union = 0
        for mask in opts:
            union |= mask
        neighbours.append(union)

    def packing_lower_bound(uncovered):
        """Greedy maximal packing of pairwise incompatible elements."""
        count = 0
        rest = uncovered
        while rest:
            bit = rest & -rest
            count += 1
            rest &= ~neighbours[bit.bit_length() - 1]
        return count

    # If the greedy cover already meets a lower bound, it is optimal.
    if best[0] <= max((universe_size + max_size - 1) // max_size,
                      packing_lower_bound(full)):
        return best[0]

    visited = {}

    def search(covered, chosen):
        if covered == full:
            if chosen < best[0]:
                best[0] = chosen
            return
        if visited.get(covered, chosen + 1) <= chosen:
            return
        visited[covered] = chosen
        uncovered = full & ~covered
        remaining = _popcount(uncovered)
        lower = max((remaining + max_size - 1) // max_size,
                    packing_lower_bound(uncovered))
        if chosen + lower >= best[0]:
            return
        # Branch on the uncovered element with the fewest covering sets:
        # every cover must pick at least one of those sets.
        options = None
        rest = uncovered
        while rest:
            bit = rest & -rest
            opts = by_element[bit.bit_length() - 1]
            if options is None or len(opts) < len(options):
                options = opts
                if len(opts) <= 1:
                    break
            rest ^= bit
        for mask in sorted(options,
                           key=lambda m: _popcount(m & uncovered),
                           reverse=True):
            search(covered | mask, chosen + 1)

    search(0, 0)
    return best[0]


def parse_and_solve(data):
    """Parse the integer token stream and return the list of answers."""
    if not data:
        return []
    pos = 0
    cases = data[pos]
    pos += 1
    answers = []
    for _ in range(cases):
        if pos + 1 >= len(data):
            break
        universe_size, set_count = data[pos], data[pos + 1]
        pos += 2
        masks = []
        for _ in range(set_count):
            if pos >= len(data):
                break
            size = data[pos]
            pos += 1
            mask = 0
            for element in data[pos:pos + size]:
                if 0 <= element < universe_size:
                    mask |= 1 << element
            pos += size
            masks.append(mask)
        answers.append(solve_one(universe_size, masks))
    return answers


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    answers = parse_and_solve(data)
    if answers:
        sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
