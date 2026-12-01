from fractions import Fraction
from math import prod


def parity_vector(rows, secret):
    return sum(((row & secret).bit_count() % 2) << i for i, row in enumerate(rows))


def interpolate(rows, n, labels):
    m = len(rows)
    augmented = [row | (((labels >> i) & 1) << n) for i, row in enumerate(rows)]
    pivots = []
    for col in range(n):
        k = len(pivots)
        pivot = next((i for i in range(k, m) if (augmented[i] >> col) & 1), None)
        if pivot is None:
            continue
        augmented[k], augmented[pivot] = augmented[pivot], augmented[k]
        for i in range(m):
            if i != k and ((augmented[i] >> col) & 1):
                augmented[i] ^= augmented[k]
        pivots.append(col)
        if len(pivots) == m:
            break
    assert len(pivots) == m
    return sum(((augmented[i] >> n) & 1) << col for i, col in enumerate(pivots))


def main():
    n = 8
    rows = [0b00010011, 0b00100101, 0b01001010, 0b10001100]
    m = len(rows)
    label_count = 1 << m
    # Integer joint weights for a uniform secret and independent noise of rate 1/4.
    joint_denominator = (1 << n) * 4**m
    expected_recovery = Fraction(3, 4)**m / (1 << (n - m))
    max_fit_residual = 0
    total_variation = Fraction(0)
    for labels in range(label_count):
        candidate = interpolate(rows, n, labels)
        residual = (parity_vector(rows, candidate) ^ labels).bit_count()
        max_fit_residual = max(max_fit_residual, residual)
        weights = [3**(m - (parity_vector(rows, s) ^ labels).bit_count()) for s in range(1 << n)]
        mass = sum(weights)
        assert Fraction(weights[candidate], mass) == Fraction(max(weights), mass) == expected_recovery
        total_variation += abs(Fraction(mass, joint_denominator) - Fraction(1, label_count)) / 2
    assert max_fit_residual == 0 and total_variation == 0
    fresh_accuracy = Fraction(1, 2) + expected_recovery / 4
    print(f'n={n}, m={m}: all {label_count} label vectors exactly fit; maximum residual = {max_fit_residual}')
    print(f'Exact total variation from independent uniform labels at fixed rows = {total_variation}')
    print(f'Optimal conditional secret recovery probability = {expected_recovery}')
    print(f'Interpolator accuracy on a fresh noisy label = {fresh_accuracy}')
    n, m = 32, 16
    rank_probability = prod(1 - Fraction(1 << i, 1 << n) for i in range(m))
    recovery = Fraction(3, 4)**m / (1 << (n - m))
    assert rank_probability > Fraction(99998, 100000)
    assert recovery < Fraction(1, 1000000)
    print(f'n={n}, m={m}: uniform random rows are full rank with probability > 0.99998')
    print(f'On full rank: exact interpolation always succeeds, but optimal secret recovery probability is {recovery} < 1/1000000')


if __name__ == '__main__':
    main()
