from collections import Counter
from itertools import combinations
from math import cos, sin


def pair_separations(centers):
    return Counter(b - a for a, b in combinations(centers, 2))


def gaps(centers):
    return tuple(b - a for a, b in zip(centers, centers[1:]))


def triple_count(centers, u, v):
    sites = set(centers)
    return sum(x + u in sites and x + v in sites for x in centers)


def sinc(x):
    return sin(x) / x if x else 1.0


def intensity(centers, qx, qy, qz):
    form = sinc(4 * qx) * sinc(2.5 * qy) * sinc(0.3 * qz)
    real = sum(cos(qz * z) for z in centers)
    imag = sum(sin(qz * z) for z in centers)
    return form**2 * (real**2 + imag**2) / len(centers)**2


def main():
    a = (0, 1, 4, 10, 12, 17)
    b = (0, 1, 8, 11, 13, 17)
    ga, gb = gaps(a), gaps(b)
    assert min(ga + gb) > 0.6
    assert ga != gb and ga != gb[::-1]
    pa, pb = pair_separations(a), pair_separations(b)
    assert pa == pb and sum(pa.values()) == 15
    triples = (triple_count(a, 1, 4), triple_count(b, 1, 4))
    assert triples == (1, 0)
    max_error = max(
        abs(intensity(a, i / 11, j / 13, k / 23)
            - intensity(b, i / 11, j / 13, k / 23))
        for i in range(3) for j in range(3) for k in range(257)
    )
    assert max_error < 5e-13
    print('Exact shared positive pair separations:', sorted(pa.elements()))
    print('Adjacent gaps A and B:', ga, gb)
    print('Largest adjacent center gap A and B:', max(ga), max(gb))
    print('Axial triple count at lags (1, 4), A and B:', triples)
    print(f'Max normalized intensity difference over 2313 3D q samples: {max_error:.3e}')
    print('Exact all-q identity: the common platelet form factor multiplies')
    print('the same structure factor, N + 2 * sum_d count(d) * cos(qz * d).')


if __name__ == '__main__':
    main()
