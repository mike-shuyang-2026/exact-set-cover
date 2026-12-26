# Exact Set Cover

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/mike-shuyang-2026/exact-set-cover/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/mike-shuyang-2026/exact-set-cover/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)


Competition: https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918

An exact minimum set cover solver in pure Python (standard library only),
written for the make.fun benchmark above.

## Problem

Given a universe `{0, ..., U - 1}` with `U <= 40` and `M <= 64` subsets,
find the smallest number of subsets whose union is the whole universe,
or report that it is impossible. Up to `T <= 64` independent cases are
solved in one run.

## Input

```
T
U M
k i1 i2 ... ik      (M lines like this, indices in [0, U - 1])
...                 (repeated for each case)
```

## Output

One line per case: the minimum number of subsets needed, or `-1` if the
universe cannot be covered.

## Example

Input:

```
2
5 4
3 0 1 2
2 2 3
2 3 4
3 0 2 4
4 3
2 0 1
2 1 2
1 0
```

Output:

```
2
-1
```

## Usage

```sh
python3 main.py < input.txt
```

## Algorithm

Subsets are stored as integer bitmasks. Empty, duplicate and dominated
subsets (a subset contained in another one) are removed first. A greedy
cover, retried from every possible first pick, gives an upper bound.
The solver then runs iterative deepening from a lower bound up to that
upper bound: a depth-limited branch-and-bound decides whether a cover
of a given size exists, branching on the uncovered element with the
fewest covering subsets (single-option elements are forced, and
branch options dominated on the still-uncovered elements are
skipped). Pruning combines a packing lower bound
(elements that no single subset can cover together each force a
distinct subset), a max-coverage lower bound, and memoisation of
visited uncovered masks. The first feasible size is optimal, so the
answer is always exact.

## License

MIT — see [LICENSE](LICENSE).