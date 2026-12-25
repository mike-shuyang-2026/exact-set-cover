import sys
sys.setrecursionlimit(10000)

def solve_one(U, sets):
    full = (1 << U) - 1
    # dedupe, drop empty, drop dominated (subset of another)
    uniq = list({s for s in sets if s})
    union = 0
    for s in uniq: union |= s
    if union != full: return -1
    uniq.sort(key=lambda s: -bin(s).count("1"))
    keep = []
    for s in uniq:
        if any(s | k == k for k in keep): continue
        keep.append(s)
    sets = keep
    # greedy upper bound
    uncovered, ub = full, 0
    while uncovered:
        best = max(sets, key=lambda s: bin(s & uncovered).count("1"))
        uncovered &= ~best; ub += 1
    best_ans = [ub]
    # sets covering each element
    by_elem = [[s for s in sets if (s >> e) & 1] for e in range(U)]
    max_size = max(bin(s).count("1") for s in sets)
    # packing lower bound precompute: for each element, elements sharing a set with it
    share = [0]*U
    for s in sets:
        m = s
        while m:
            b = m & -m; e = b.bit_length()-1; share[e] |= s; m ^= b
    def lower_bound(uncovered):
        cnt = bin(uncovered).count("1")
        lb = (cnt + max_size - 1)//max_size
        # greedy maximal packing: elements pairwise not co-coverable
        rem, pack = uncovered, 0
        while rem:
            b = rem & -rem; e = b.bit_length()-1
            pack += 1; rem &= ~share[e]
        return max(lb, pack)
    def dfs(uncovered, chosen):
        if not uncovered:
            if chosen < best_ans[0]: best_ans[0] = chosen
            return
        if chosen + lower_bound(uncovered) >= best_ans[0]: return
        # branch on uncovered element with fewest covering sets (that add coverage)
        rem, pick, pick_sets = uncovered, -1, None
        while rem:
            b = rem & -rem; e = b.bit_length()-1; rem ^= b
            cand = [s for s in by_elem[e] if s & uncovered]
            if pick_sets is None or len(cand) < len(pick_sets):
                pick, pick_sets = e, cand
                if len(cand) <= 1: break
        # try most-covering first
        pick_sets.sort(key=lambda s: -bin(s & uncovered).count("1"))
        for s in pick_sets:
            dfs(uncovered & ~s, chosen + 1)
    dfs(full, 0)
    return best_ans[0]

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data: return
    it = iter(data); t = next(it); out = []
    for _ in range(t):
        try: U = next(it); M = next(it)
        except StopIteration: break
        sets = []
        for _ in range(M):
            k = next(it); mask = 0
            for _ in range(k): mask |= 1 << next(it)
            sets.append(mask)
        out.append(str(solve_one(U, sets)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))

if __name__ == "__main__":
    main()
