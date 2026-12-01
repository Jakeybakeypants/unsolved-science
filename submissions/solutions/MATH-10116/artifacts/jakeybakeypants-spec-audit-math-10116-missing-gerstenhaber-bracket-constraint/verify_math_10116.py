from itertools import product

# Integer structure constants give exact calculations over Q[x]/(x^3).
ZERO = (0, 0, 0)
ONE = (1, 0, 0)
X = (0, 1, 0)
X2 = (0, 0, 1)
BASIS = (ONE, X, X2)


def add(a, b):
    return tuple(u + v for u, v in zip(a, b))


def sub(a, b):
    return tuple(u - v for u, v in zip(a, b))


def mul(a, b):
    return tuple(sum(a[i] * b[k - i] for i in range(k + 1)) for k in range(3))


def D(a):
    return (0, a[1], 2 * a[2])


def E(a):
    return (0, 0, a[1])


def main():
    pairs = tuple(product(BASIS, repeat=2))
    # Bilinearity makes the basis checks exhaustive in degrees zero and one.
    boundaries = [sub(mul(a, b), mul(b, a)) for a, b in pairs]
    failures = [
        (derivation.__name__, a, b)
        for derivation, (a, b) in product((D, E), pairs)
        if derivation(mul(a, b)) != add(mul(derivation(a), b), mul(a, derivation(b)))
    ]
    canonical = tuple(sub(D(E(a)), E(D(a))) for a in BASIS)
    # The bracket from an E2 action factoring through Com is zero.
    through_com = (ZERO,) * len(BASIS)
    assert all(value == ZERO for value in boundaries)
    assert not failures
    assert canonical == tuple(E(a) for a in BASIS)
    assert canonical[1] == X2
    assert through_com[1] == ZERO
    print(f'Nonzero d:C^0 -> C^1 basis evaluations: {sum(value != ZERO for value in boundaries)}/9')
    print(f'Leibniz failures for D and E: {len(failures)}/18')
    print(f'Canonical HH^1 bracket [D,E] evaluated at x: {canonical[1]} in basis (1,x,x^2)')
    print(f'Com-factorized HH^1 bracket evaluated at x: {through_com[1]}')
    print(f'Exact discrepancy in the x^2 coefficient: {canonical[1][2] - through_com[1][2]}')


if __name__ == '__main__':
    main()
