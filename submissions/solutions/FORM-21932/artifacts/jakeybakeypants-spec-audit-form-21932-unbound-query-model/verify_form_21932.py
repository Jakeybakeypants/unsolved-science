from fractions import Fraction
from itertools import combinations


def main():
    n = 8
    inputs = range(1 << n)
    truth = tuple(int(x != 0) for x in inputs)

    # A deterministic zero-error tree must distinguish zero from every
    # singleton on its zero-input path. Every proper query set misses one.
    proper_sets = 0
    for size in range(n):
        for coords in combinations(range(n), size):
            mask = sum(1 << i for i in coords)
            witness = next(1 << i for i in range(n) if not (mask & (1 << i)))
            assert (witness & mask) == (0 & mask)
            assert truth[witness] != truth[0]
            proper_sets += 1
    assert proper_sets == 255
    assert len({x & ((1 << n) - 1) for x in inputs}) == len(truth)
    print(f'Deterministic zero-error complexity: {n}; {proper_sets} proper zero-path query sets fail')

    # Select four coordinates uniformly. On an all-zero sample, answer
    # one for exactly one of three equally likely coin outcomes.
    masks = tuple(sum(1 << i for i in coords) for coords in combinations(range(n), 4))
    assert len(masks) == 70 and len(set(masks)) == 70
    assert all(mask.bit_count() == 4 for mask in masks)
    success = []
    for x in inputs:
        correct = sum(int(int(bool(x & mask) or coin == 0) == truth[x])
                      for mask in masks for coin in range(3))
        success.append(Fraction(correct, 3 * len(masks)))
    assert success[0] == Fraction(2, 3)
    assert all(success[1 << i] == Fraction(2, 3) for i in range(n))
    assert min(success) == Fraction(2, 3)

    # For a fixed seed whose zero-input answer is zero, only queried
    # singleton coordinates can produce a different transcript. For a
    # seed whose zero-input answer is one, credit all singleton inputs.
    # Thus average singleton success is at most p + (1-p)*3/8,
    # where p is the probability of answering one on the zero input.
    limit = Fraction(1, 3)
    average_cap = max(p + (1 - p) * Fraction(3, n) for p in (Fraction(0), limit))
    assert average_cap == Fraction(7, 12) < 1 - limit
    print(f'Four queries: worst-case success {min(success)} over {len(truth)} inputs and {3 * len(masks)} equally likely seeds')
    print(f'At most three queries: average singleton success at most {average_cap}, below required {1 - limit}')
    print('Same OR_8 truth table, two exactly certified optimal query counts: 8 and 4.')


if __name__ == '__main__':
    main()
