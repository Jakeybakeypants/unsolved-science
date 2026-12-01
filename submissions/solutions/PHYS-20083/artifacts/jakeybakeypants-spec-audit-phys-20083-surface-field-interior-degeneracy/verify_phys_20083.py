from fractions import Fraction as F
from math import prod

O = (0, 0, 0)
ONE = {O: 1}
X = {(1, 0, 0): 1}
Y = {(0, 1, 0): 1}
Z = {(0, 0, 1): 1}


def add(*polys):
    out = {}
    for p in polys:
        for k, v in p.items():
            out[k] = out.get(k, 0) + v
    return {k: v for k, v in out.items() if v}


def scale(p, a):
    return {k: a * v for k, v in p.items() if a * v}


def mul(p, q):
    return add(*({tuple(i + j for i, j in zip(k, l)): v * w}
                 for k, v in p.items() for l, w in q.items()))


def d(p, axis):
    return {tuple(v - int(i == axis) for i, v in enumerate(k)): k[axis] * c
            for k, c in p.items() if k[axis]}


def odd_factorial(n):
    return prod(range(1, n + 1, 2))


def ball_mean(p):
    # Uniform unit-ball monomial moments, normalized by the ball volume.
    return sum((F(3 * c * prod(odd_factorial(i - 1) for i in k),
                  odd_factorial(sum(k) + 3))
                for k, c in p.items() if all(i % 2 == 0 for i in k)), F(0))


def main():
    q = add(ONE, *(scale(mul(t, t), -1) for t in (X, Y, Z)))
    base = ({}, {}, ONE)
    results = []
    for a in (0, 5, -5):
        factors = (scale(Y, -a), scale(X, a), {})
        field = tuple(add(b, mul(q, s)) for b, s in zip(base, factors))
        # Divisibility by q certifies full vector equality on the sphere.
        for p, b, s in zip(field, base, factors):
            assert add(p, scale(b, -1)) == mul(q, s)
        assert add(*(d(p, i) for i, p in enumerate(field))) == {}
        assert add(*(mul(p, t) for p, t in zip(field, (X, Y, Z)))) == Z
        energy_ratio = ball_mean(add(*(mul(p, p) for p in field)))
        curl_z = add(d(field[1], 0), scale(d(field[0], 1), -1)).get(O, 0)
        results.append((energy_ratio, curl_z))
        print(f'a={a:+d}: exact full surface match, div B=0, E/E_base={energy_ratio}, center curl_z={curl_z:+d}')
    assert results == [(F(1), 0), (F(143, 63), 10), (F(143, 63), -10)]
    print('One full surface field admits different interior energies and opposite center currents.')
    print('This tests a boundary-only formalization, not a deployed verifier.')


if __name__ == '__main__':
    main()
