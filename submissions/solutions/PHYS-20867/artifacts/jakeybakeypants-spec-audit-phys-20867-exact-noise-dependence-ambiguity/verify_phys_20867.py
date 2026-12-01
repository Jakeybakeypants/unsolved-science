from collections import Counter
from fractions import Fraction
from itertools import product

SIGNS = (-1, 1)


def iid_distribution(times):
    outcomes = tuple(product(SIGNS, repeat=len(times)))
    return {outcome: Fraction(1, len(outcomes)) for outcome in outcomes}


def block_distribution(times):
    distribution = Counter()
    for phase in range(3):
        locations = [divmod(time + phase, 3) for time in times]
        blocks = sorted({block for block, _ in locations})
        phase_counts = Counter()
        for signs in product(SIGNS, repeat=2 * len(blocks)):
            values = {}
            for index, block in enumerate(blocks):
                a, b = signs[2 * index:2 * index + 2]
                values[block] = (a, b, a * b)
            outcome = tuple(values[block][offset] for block, offset in locations)
            phase_counts[outcome] += 1
        for outcome, count in phase_counts.items():
            distribution[outcome] += Fraction(count, 3 * 4 ** len(blocks))
    return distribution


def triple_moment(distribution):
    return sum(a * b * c * weight for (a, b, c), weight in distribution.items())


def main():
    assert block_distribution((0,)) == iid_distribution((0,))
    for lag in range(1, 33):
        times = (0, lag)
        assert block_distribution(times) == iid_distribution(times)

    times = (0, 1, 2)
    iid = iid_distribution(times)
    blocks = block_distribution(times)
    assert triple_moment(iid) == 0
    assert triple_moment(blocks) == Fraction(1, 3)
    assert iid[(1, 1, 1)] == Fraction(1, 8)
    assert blocks[(1, 1, 1)] == Fraction(1, 6)

    print('Exact one-point and two-point laws match at lags 1 through 32.')
    print('For any nonzero lag, signs in the same block are pairwise independent, and signs in distinct blocks are independent.')
    print(f'Consecutive triple moment, IID and block noise: {triple_moment(iid)}, {triple_moment(blocks)}')
    print(f'Probability of three consecutive +1 values, IID and block noise: {iid[(1, 1, 1)]}, {blocks[(1, 1, 1)]}')


if __name__ == '__main__':
    main()
