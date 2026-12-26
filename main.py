#!/usr/bin/env python3
"""Exact minimum set cover solver (Python standard library only).

Input format:
    T
    For each of the T cases:
        U M
        M lines, each: k followed by k element indices in [0, U - 1]

Output, one line per case:
    The minimum number of subsets whose union is {0, ..., U - 1},
    or -1 if the universe cannot be covered.

Method:
    * Subsets are stored as Python integer bitmasks (U <= 40).
    * Empty, duplicate and dominated subsets are removed up front
      (a subset contained in another can never help an optimal cover).
    * A greedy cover (tried from every possible first pick) gives an
      upper bound.
    * Iterative deepening from a lower bound up to that upper bound:
      a depth-limited branch-and-bound decides whether a cover of a
      given size exists.  Branching picks the uncovered element with
      the fewest covering subsets (a single option is forced, and
      branch options whose newly covered elements are contained in
      another option's are skipped); pruning uses a packing lower
      bound (elements no single subset can cover together each need
      their own subset) and a max-coverage lower bound, both with
      early exit once they exceed the remaining budget, plus
      memoisation of visited uncovered masks.
"""

import sys

try:
    _popcount = int.bit_count  # Python 3.8+ / 3.10+ fast path
except AttributeError:  # pragma: no cover - very old interpreters
    def _popcount(x):
        return bin(x).count("1")


def _greedy_upper_bound(masks, full):
    """Best greedy cover size, trying every subset as the first pick."""
    best = len(masks) + 1
    # Plain greedy first, then greedy seeded with each single subset.
    seeds = [0] + masks
    for seed in seeds:
        uncovered = full & ~seed
        count = 1 if seed else 0
        while uncovered:
            pick = 0
            pick_gain = 0
            for mask in masks:
                gain = _popcount(mask & uncovered)
                if gain > pick_gain:
                    pick_gain = gain
                    pick = mask
            if pick_gain == 0:
                count = len(masks) + 1
                break
            uncovered &= ~pick
            count += 1
            if count >= best:
                break
        if count < best:
            best = count
    return best


def solve_one(universe_size, raw_masks):
    """Return the exact minimum cover size, or -1 if impossible."""
    if universe_size == 0:
        return 0
    full = (1 << universe_size) - 1

    # Drop empty subsets and duplicates.
    masks = list({mask & full for mask in raw_masks if mask & full})
    if not masks:
        return -1

    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1

    # Dominated-subset removal: if A is a subset of B, some optimal
    # cover avoids A (swap A for B), so A can be discarded.
    masks.sort(key=_popcount, reverse=True)
    kept = []
    for mask in masks:
        dominated = False
        for other in kept:
            if mask | other == other:
                dominated = True
                break
        if not dominated:
            kept.append(mask)
    masks = kept

    # Subsets covering each element, and for the packing bound the set
    # of elements that can share a subset with each element.
    covering = [[] for _ in range(universe_size)]
    co_coverable = [0] * universe_size
    for mask in masks:
        rest = mask
        while rest:
            bit = rest & -rest
            element = bit.bit_length() - 1
            covering[element].append(mask)
            co_coverable[element] |= mask
            rest ^= bit
    covering = [tuple(options) for options in covering]

    upper = _greedy_upper_bound(masks, full)
    if upper == 1:
        return 1

    def lower_bound(uncovered, cap):
        """Admissible lower bound on subsets still needed.

        May stop early and return any value greater than ``cap`` once
        the bound is known to exceed it; callers only compare against
        ``cap``.
        """
        remaining = _popcount(uncovered)
        max_gain = 0
        for mask in masks:
            gain = _popcount(mask & uncovered)
            if gain > max_gain:
                max_gain = gain
                if max_gain == remaining:
                    break
        bound = -(-remaining // max_gain)  # ceil division
        if bound > cap:
            return bound

        # Packing bound: greedily collect uncovered elements that are
        # pairwise impossible to cover with one subset.  Each such
        # element forces a distinct subset in any cover.
        candidates = uncovered
        packing = 0
        while candidates:
            # Pick the candidate blocking the fewest other candidates,
            # which tends to make the packing larger (stronger bound).
            chosen_bit = 0
            chosen_block = None
            rest = candidates
            while rest:
                bit = rest & -rest
                element = bit.bit_length() - 1
                block = _popcount(co_coverable[element] & candidates)
                if chosen_block is None or block < chosen_block:
                    chosen_block = block
                    chosen_bit = bit
                    if block == 1:
                        break
                rest ^= bit
            element = chosen_bit.bit_length() - 1
            packing += 1
            if packing > cap:
                return packing
            candidates &= ~co_coverable[element]
        if packing > bound:
            bound = packing
        return bound

    global_lower = lower_bound(full, upper)
    if global_lower >= upper:
        return upper

    sys.setrecursionlimit(10000)

    # Iterative deepening: test cover sizes from the lower bound up.
    # The first feasible size is optimal; if none below the greedy
    # bound works, the greedy bound itself is optimal.
    for limit in range(global_lower, upper):
        # uncovered mask -> smallest "chosen" count already failed
        failed = {}

        def search(uncovered, chosen):
            entry_uncovered, entry_chosen = uncovered, chosen
            while True:
                if uncovered == 0:
                    return True
                previous = failed.get(uncovered)
                if previous is not None and previous <= chosen:
                    return False
                if chosen + lower_bound(uncovered, limit - chosen) > limit:
                    failed[entry_uncovered] = entry_chosen
                    failed[uncovered] = chosen
                    return False

                # Branch on the uncovered element with fewest options.
                branch_options = None
                rest = uncovered
                while rest:
                    bit = rest & -rest
                    element = bit.bit_length() - 1
                    options = covering[element]
                    if branch_options is None or len(options) < len(branch_options):
                        branch_options = options
                        if len(options) == 1:
                            break
                    rest ^= bit

                if len(branch_options) > 1:
                    break
                # Only one subset covers this element: it is forced.
                uncovered &= ~branch_options[0]
                chosen += 1

            # Try subsets covering the most still-uncovered elements
            # first, so feasible branches succeed early.  Skip an
            # option whose newly covered elements are contained in an
            # earlier option's: swapping it for that option never
            # hurts, so it cannot lead to a better cover.
            gains = sorted(
                ((_popcount(mask & uncovered), mask) for mask in branch_options),
                reverse=True,
            )
            options = []
            for _, mask in gains:
                newly = mask & uncovered
                if any(newly | (kept & uncovered) == (kept & uncovered)
                       for kept in options):
                    continue
                options.append(mask)
            for mask in options:
                if search(uncovered & ~mask, chosen + 1):
                    return True
            failed[entry_uncovered] = entry_chosen
            failed[uncovered] = chosen
            return False

        if search(full, 0):
            return limit
    return upper


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 0
    test_cases = data[pos]
    pos += 1
    answers = []
    for _ in range(test_cases):
        if pos + 1 >= len(data):
            break
        universe_size = data[pos]
        subset_count = data[pos + 1]
        pos += 2
        masks = []
        for _ in range(subset_count):
            if pos >= len(data):
                break
            size = data[pos]
            pos += 1
            mask = 0
            for _ in range(size):
                if pos >= len(data):
                    break
                element = data[pos]
                pos += 1
                if 0 <= element < universe_size:
                    mask |= 1 << element
            masks.append(mask)
        answers.append(str(solve_one(universe_size, masks)))
    sys.stdout.write("\n".join(answers))
    if answers:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
