from fractions import Fraction
from math import prod


def main():
    grid = tuple(Fraction(i, 4) for i in range(-4, 5))
    probes = tuple((x, y) for x in grid for y in grid)
    roots = tuple(sorted({x for x, y in probes}))
    witness = (Fraction(1, 8), Fraction(0))

    def reference(x, y):
        return x * y

    def correction(x):
        return prod((x - a for a in roots), start=Fraction(1))

    assert correction(witness[0]) != 0
    scale = Fraction(1000) / correction(witness[0])

    def candidate(x, y):
        return x * y + scale * correction(x)

    errors = [abs(candidate(x, y) - reference(x, y)) for x, y in probes]
    assert max(errors) == 0
    expected = reference(*witness)
    actual = candidate(*witness)
    assert expected == 0 and actual == 1000
    print(f'Exact rational probes matched: {sum(e == 0 for e in errors)}/{len(errors)}')
    print(f'Maximum exact probe error: {max(errors)}')
    print(f'Correction degree: {len(roots)}')
    print(f'In-domain witness: x={witness[0]}, y={witness[1]}')
    print(f'Expected: {expected}; candidate: {actual}; exact error: {abs(actual - expected)}')
    print('The candidate matches every probe but violates the zero-input law f(x, 0) = 0.')


if __name__ == '__main__':
    main()
