from fractions import Fraction
from itertools import combinations
from math import comb

# Synthetic test of one empirical interpretation of pedagogical significance.
# Four of eight classrooms are assigned to the intervention. Each has 100 pupils.
# Entries are counts meeting a binary outcome, with treated classrooms first.
CASES = {
    'separated classrooms': (65, 65, 65, 65, 35, 35, 35, 35),
    'mixed classrooms': (80, 80, 80, 20, 80, 20, 20, 20),
}


def pupil_p(treated_successes, total_successes, per_arm):
    total_pupils = 2 * per_arm
    cutoff = abs(2 * treated_successes - total_successes)
    low = max(0, per_arm - (total_pupils - total_successes))
    high = min(per_arm, total_successes)
    tail = sum(
        comb(total_successes, k) * comb(total_pupils - total_successes, per_arm - k)
        for k in range(low, high + 1)
        if abs(2 * k - total_successes) >= cutoff
    )
    return Fraction(tail, comb(total_pupils, per_arm))


def classroom_p(counts):
    total = sum(counts)
    cutoff = abs(2 * sum(counts[:4]) - total)
    tail = sum(
        abs(2 * sum(counts[i] for i in treated) - total) >= cutoff
        for treated in combinations(range(8), 4)
    )
    return Fraction(tail, comb(8, 4))


def main():
    threshold = Fraction(1, 20)
    observed = []
    for name, counts in CASES.items():
        treated = sum(counts[:4])
        control = sum(counts[4:])
        assert (treated, control) == (260, 140)
        effect = Fraction(treated - control, 400)
        pooled = pupil_p(treated, treated + control, 400)
        clustered = classroom_p(counts)
        observed.append((pooled, clustered))
        print(f'{name}: treated={treated}/400, control={control}/400, difference={float(effect):+.0%}')
        print(f'  pupil-shuffle p={float(pooled):.6g}; classroom-shuffle p={float(clustered):.6f}')
        print(f'  passes illustrative 0.05 cutoff: pupil={pooled <= threshold}, classroom={clustered <= threshold}')
    first, second = observed
    assert first[0] == second[0] < Fraction(1, 10**12)
    assert first[1] == Fraction(2, 70) < threshold < Fraction(34, 70) == second[1]
    print('PROOF: identical pooled evidence hides opposite decisions under the actual classroom assignment design.')


if __name__ == '__main__':
    main()
