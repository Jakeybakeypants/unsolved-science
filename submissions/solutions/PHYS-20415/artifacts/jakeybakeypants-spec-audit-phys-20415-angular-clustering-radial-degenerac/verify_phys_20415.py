from collections import Counter
from fractions import Fraction
from itertools import combinations


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def squared_distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def observables(shells):
    rays = [(3, 0, 4), (0, 3, 4), (-3, 0, 4), (0, -3, 4)]
    points = [tuple(shell * x for x in ray) for shell, ray in zip(shells, rays)]
    radii = [5 * shell for shell in shells]
    assert all(dot(p, p) == r * r for p, r in zip(points, radii))
    sky = Counter(tuple(Fraction(x, r) for x in p) for p, r in zip(points, radii))
    angular = Counter()
    spatial = Counter()
    for (a, ra), (b, rb) in combinations(zip(points, radii), 2):
        angular[Fraction(dot(a, b), ra * rb)] += 1
        spatial[squared_distance(a, b)] += 1
    close = Fraction(sum(n for d2, n in spatial.items() if d2 < 25), sum(spatial.values()))
    return sky, Counter(radii), angular, spatial, close


def main():
    a = observables([1, 1, 2, 2])
    b = observables([1, 2, 1, 2])
    assert a[:3] == b[:3]
    assert a[2] == {Fraction(7, 25): 2, Fraction(16, 25): 4}
    assert a[4] == Fraction(1, 6) and b[4] == 0
    print('Identical projected catalogs and radial counts:', dict(sorted(a[1].items())))
    print('Identical angular pair counts by cosine:', [(str(mu), n) for mu, n in sorted(a[2].items())])
    print('Catalog A squared 3D separation counts:', dict(sorted(a[3].items())))
    print('Catalog B squared 3D separation counts:', dict(sorted(b[3].items())))
    print(f'3D pair fraction at separation below 5: A={a[4]}, B={b[4]}')


if __name__ == '__main__':
    main()
