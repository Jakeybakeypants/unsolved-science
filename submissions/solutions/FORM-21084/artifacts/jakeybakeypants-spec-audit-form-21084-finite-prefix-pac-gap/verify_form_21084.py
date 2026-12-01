from fractions import Fraction
from itertools import product


def predict(sample, point, coin, randomized):
    for seen_point, label in sample:
        if seen_point == point:
            return label
    return (point + coin) % 2 if randomized else 0


def check_block(sample_size, randomized):
    block_size = 4 * sample_size
    points = range(block_size)
    samples = list(product(points, repeat=sample_size))
    coins = range(2 if randomized else 1)
    trials = len(samples) * len(coins)
    total_mistakes = 0
    worst_failures = -1
    witness = None
    for labels in product((0, 1), repeat=block_size):
        failures = 0
        for indices in samples:
            sample = tuple((point, labels[point]) for point in indices)
            for coin in coins:
                mistakes = sum(
                    predict(sample, point, coin, randomized) != labels[point]
                    for point in points
                )
                total_mistakes += mistakes
                failures += 8 * mistakes > block_size
        if failures > worst_failures:
            worst_failures, witness = failures, labels
    mean_risk = Fraction(total_mistakes, (2 ** block_size) * trials * block_size)
    worst_failure = Fraction(worst_failures, trials)
    assert mean_risk >= Fraction(3, 8)
    assert worst_failure >= Fraction(2, 7) > Fraction(1, 4)
    print(f'n={sample_size}, randomized={randomized}, block={block_size}')
    print(f'  Exact mean risk across labelings: {mean_risk}')
    print(f'  Witness labels: {witness}; exact P(risk > 1/8): {worst_failure}')


def check_prefix_collision():
    prefix = range(8)
    zero = frozenset()
    anchor = frozenset({0})
    hidden_block = range(8, 12)
    base_supports = (zero, anchor)
    base_restrictions = {frozenset(support.intersection(prefix)) for support in base_supports}
    for labels in product((0, 1), repeat=len(hidden_block)):
        hidden_support = frozenset(point for point, label in zip(hidden_block, labels) if label)
        extended_supports = (*base_supports, hidden_support)
        assert {frozenset(support.intersection(prefix)) for support in extended_supports} == base_restrictions
        assert any(0 in support for support in extended_supports)
        assert any(0 not in support for support in extended_supports)
        for left, right in product(range(12), repeat=2):
            if left != right:
                patterns = {(left in support, right in support) for support in extended_supports}
                assert len(patterns) < 4
    bound = Fraction(7, 8) ** 11
    assert bound < Fraction(1, 4)
    print('All 16 hidden labelings preserve the exact prefix restrictions and VC dimension 1.')
    print(f'Base-class failure bound at n=11 and epsilon=1/8: {bound} < 1/4')


if __name__ == '__main__':
    check_prefix_collision()
    for sample_size in (1, 2):
        for randomized in (False, True):
            check_block(sample_size, randomized)
  