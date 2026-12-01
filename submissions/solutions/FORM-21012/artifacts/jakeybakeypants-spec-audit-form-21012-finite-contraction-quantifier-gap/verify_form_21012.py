from fractions import Fraction
from itertools import combinations, permutations


def distance(i, j):
    if i == j:
        return Fraction(0)
    return 1 + Fraction(1, min(i, j) + 1)


def shift(i):
    return i + 1


def capped_shift(i, cap):
    return min(shift(i), cap)


def audit_finite(cap):
    points = range(cap + 1)
    ratios = [
        distance(capped_shift(i, cap), capped_shift(j, cap)) / distance(i, j)
        for i, j in combinations(points, 2)
    ]
    best_q = max(ratios)
    assert best_q == 1 - Fraction(1, cap * cap) < 1
    fixed = [i for i in points if capped_shift(i, cap) == i]
    assert fixed == [cap]
    assert all(capped_shift(i, cap) == shift(i) for i in range(cap))
    print(f'Finite model: size={cap + 1}, pairs={len(ratios)}, exact best q={best_q}, fixed={fixed}')


def main():
    for x, u, v, y in permutations(range(8), 4):
        assert distance(x, y) <= distance(x, u) + distance(u, v) + distance(v, y)
    for cap in (4, 16, 64, 128):
        audit_finite(cap)
    print('Infinite model: off-diagonal distances exceed 1, so every Cauchy sequence is eventually constant.')
    print('For a < b < c the two distances from a are equal and largest, so the space is ultrametric and hence rectangular.')
    print('For i < j the shift ratio is exactly 1 - 1/(i+2)^2: every pair contracts strictly, but the supremum is 1.')
    for q in (Fraction(9, 10), Fraction(999, 1000), Fraction(999999, 1000000)):
        i = q.denominator
        j = i + 1
        ratio = distance(shift(i), shift(j)) / distance(i, j)
        assert q < ratio == 1 - Fraction(1, (i + 2) ** 2) < 1
        print(f'Uniform bound refuted: q={q}, witness=({i}, {j}), exact ratio={ratio}')
    print('The infinite shift has no fixed point because T(i)=i+1 for every natural i.')
    print('Exact finite checks cannot distinguish pointwise strict decrease from a uniform contractive factor.')


if __name__ == '__main__':
    main()
