from fractions import Fraction
from math import comb


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return (y * w - z * v, z * u - x * w, x * v - y * u)


def scatter(vectors):
    return tuple(tuple(sum(v[i] * v[j] for v in vectors) for j in range(3))
                 for i in range(3))


def exact_sign_tail(n, observed):
    count = sum(comb(n, k) for k in range(n + 1) if abs(2 * k - n) >= observed)
    return Fraction(count, 2 ** n)


def main():
    positions = tuple((sx * x, sy * y, 0) for x, y in ((3, 4), (4, 3))
                      for sx in (-1, 1) for sy in (-1, 1))
    coherent = tuple((-y, x, 0) for x, y, z in positions)
    balanced = tuple(tuple((-1) ** i * component for component in velocity)
                     for i, velocity in enumerate(coherent))
    expected_scatter = ((100, 0, 0), (0, 100, 0), (0, 0, 0))
    assert tuple(map(sum, zip(*positions))) == (0, 0, 0)
    assert scatter(positions) == expected_scatter
    assert scatter(coherent) == scatter(balanced) == expected_scatter
    print('Both catalogs: centered position scatter diagonal (100, 100, 0), RMS plane thickness 0')
    print('Both catalogs: identical velocity second moments, squared speeds 25, and radial velocities 0')
    results = []
    for label, velocities in (('Coherent', coherent), ('Balanced', balanced)):
        assert all(dot(v, v) == 25 and dot(r, v) == 0 for r, v in zip(positions, velocities))
        poles = tuple(cross(r, v) for r, v in zip(positions, velocities))
        assert all(px == py == 0 and abs(pz) == 25 for px, py, pz in poles)
        signs = tuple(pz // 25 for px, py, pz in poles)
        n = len(signs)
        imbalance = abs(sum(signs))
        fraction = Fraction(n + imbalance, 2 * n)
        resultant = Fraction(imbalance, n)
        tail = exact_sign_tail(n, imbalance)
        results.append((fraction, resultant, tail))
        print(f'{label}: dominant rotation fraction={fraction}, signed pole resultant={resultant}, exact two-sided fair-sign p={tail}')
    assert results == [(Fraction(1), Fraction(1), Fraction(1, 128)),
                       (Fraction(1, 2), Fraction(0), Fraction(1))]
    print('An exact plane-fit certificate is identical for these two distinct orbital configurations.')


if __name__ == '__main__':
    main()
