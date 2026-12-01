from itertools import product


def hamming(left, right):
    return sum(a != b for a, b in zip(left, right, strict=True))


def edit_distance(left, right, gap_cost):
    previous = [j * gap_cost for j in range(len(right) + 1)]
    for i, a in enumerate(left, start=1):
        current = [i * gap_cost]
        for j, b in enumerate(right, start=1):
            current.append(min(
                previous[j] + gap_cost,
                current[j - 1] + gap_cost,
                previous[j - 1] + (a != b),
            ))
        previous = current
    return previous[-1]


def main():
    # Use abstract binary strings and exact integer arithmetic.
    gap_cost = 3
    cutoff = 2 * gap_cost
    checked = 0
    mismatches = 0
    for length in range(cutoff + 1):
        words = list(product('01', repeat=length))
        for left in words:
            for right in words:
                mismatches += hamming(left, right) != edit_distance(left, right, gap_cost)
                checked += 1
    assert (checked, mismatches) == (5461, 0)
    print(f'Exhaustive equal-length suite through length {cutoff}: {checked} ordered pairs, {mismatches} exact score mismatches')

    # One deletion and one insertion align the alternating strings.
    for length in (cutoff + 1, 64):
        left = ('01' * length)[:length]
        right = ('10' * length)[:length]
        substitutions_only = hamming(left, right)
        gaps_allowed = edit_distance(left, right, gap_cost)
        assert (substitutions_only, gaps_allowed) == (length, cutoff)
        print(f'Length {length}: substitution-only score {substitutions_only}, edit score {gaps_allowed}, exact error {substitutions_only - gaps_allowed}')


if __name__ == '__main__':
    main()
