import sys
sys.setrecursionlimit(10000)


def solve_one(universe, masks):
    full = (1 << universe) - 1
    masks = [m for m in masks if m]
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # Drop dominated sets: keep only maximal masks.
    masks = sorted(set(masks), key=lambda m: -bin(m).count("1"))
    kept = []
    for m in masks:
        if not any(m | k == k for k in kept):
            kept.append(m)
    masks = kept
    best = [len(masks) + 1]
    # Greedy upper bound.
    covered, greedy = 0, 0
    while covered != full:
        m = max(masks, key=lambda x: bin(x & ~covered).count("1"))
        covered |= m
        greedy += 1
    best[0] = greedy
    by_element = [[] for _ in range(universe)]
    for m in masks:
        mm = m
        while mm:
            bit = mm & -mm
            by_element[bit.bit_length() - 1].append(m)
            mm ^= bit
    max_size = bin(masks[0]).count("1")

    def search(covered, chosen):
        if covered == full:
            if chosen < best[0]:
                best[0] = chosen
            return
        remaining = bin(full & ~covered).count("1")
        lower = (remaining + max_size - 1) // max_size
        if chosen + lower >= best[0]:
            return
        # Branch on the uncovered element with fewest covering sets.
        uncovered = full & ~covered
        pick, options = None, None
        while uncovered:
            bit = uncovered & -uncovered
            element = bit.bit_length() - 1
            opts = by_element[element]
            if options is None or len(opts) < len(options):
                pick, options = element, opts
                if len(opts) <= 1:
                    break
            uncovered ^= bit
        for m in sorted(options, key=lambda x: -bin(x & ~covered).count("1")):
            search(covered | m, chosen + 1)

    search(0, 0)
    return best[0]


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 0
    cases = data[pos]
    pos += 1
    answers = []
    for _ in range(cases):
        universe, count = data[pos], data[pos + 1]
        pos += 2
        masks = []
        for _ in range(count):
            size = data[pos]
            pos += 1
            mask = 0
            for element in data[pos:pos + size]:
                mask |= 1 << element
            pos += size
            masks.append(mask)
        answers.append(str(solve_one(universe, masks)))
    sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
