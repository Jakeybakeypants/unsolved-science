from fractions import Fraction
from math import prod


def baseline(t):
    # sin(2 arctan(t)) and tanh(artanh(t)) are both rational for rational t in (0, 1).
    sine = 2 * t / (1 + t * t)
    hyperbolic_tangent = t
    return sine * sine + hyperbolic_tangent * hyperbolic_tangent


def main():
    points = tuple(Fraction(k, 65) for k in range(1, 65))
    witness = Fraction(1, 2)
    assert witness not in points

    def vanishing_polynomial(t):
        return prod(t - point for point in points)

    normalizer = vanishing_polynomial(witness)
    assert normalizer != 0

    def candidate(t):
        return baseline(t) - (baseline(witness) + 1) * (vanishing_polynomial(t) / normalizer) ** 2

    checked = [candidate(t) for t in points]
    assert checked == [baseline(t) for t in points]
    assert min(checked) > 0
    assert baseline(witness) == Fraction(89, 100)
    assert candidate(witness) == -1
    print(f'Exact nonnegativity checks passed: {len(checked)}/{len(points)}')
    print(f'Exact matches against the true baseline: {len(points)}/{len(points)}')
    print(f'At t={witness}: baseline={baseline(witness)}, candidate={candidate(witness)}')


if __name__ == '__main__':
    main()
