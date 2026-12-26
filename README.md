# exact-set-cover

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/mike-shuyang-2026/exact-set-cover/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/mike-shuyang-2026/exact-set-cover/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Competition: https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918

Exact minimum set cover in pure Python: given a universe and a
collection of subsets, find the smallest number of subsets whose
union is the whole universe, or report that it is impossible.

## Input / output

All input is whitespace-separated integers:

```
T                number of test cases
n m              universe size n (elements 0..n-1), number of sets m
k e1 e2 ... ek   one set: its size k, then its elements
...              m such sets, then the next case
```

Output is one line per case: the minimum number of sets needed,
or `-1` if the sets cannot cover the universe. An empty universe
(`n = 0`) needs `0` sets.

Example:

```
$ printf '2\n6 5\n3 0 1 2\n3 3 4 5\n2 0 3\n2 1 4\n2 2 5\n3 1\n2 0 1\n' | python3 main.py
2
-1
```

## Method

Branch and bound over bitmasks (Python integers, so the universe
is not limited to a machine word):

- Duplicate and dominated sets are removed first: a set contained
  in another set is never needed in a minimum cover.
- A greedy cover provides the initial upper bound; if it already
  meets a lower bound, it is returned immediately.
- Search branches on the uncovered element contained in the
  fewest sets (every cover must choose one of those sets), trying
  the sets that cover the most new elements first.
- Two lower bounds prune the search: a counting bound
  (`ceil(remaining / largest set size)`) and a packing bound
  (uncovered elements that pairwise share no set each need a
  distinct set).
- Covered states already reached with no more sets are memoised
  and never searched again.

Set cover is NP-hard, so worst-case running time is exponential;
the bounds above keep moderate instances fast in practice.

## Run

```
python3 main.py < input.txt
```
