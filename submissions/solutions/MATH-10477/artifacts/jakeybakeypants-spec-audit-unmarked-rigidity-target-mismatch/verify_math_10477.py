from math import lcm


def det(a):
    return a[0][0] * a[1][1] - a[0][1] * a[1][0]


def reduce_matrix(a, m):
    return tuple(tuple(x % m for x in row) for row in a)


def main():
    # Integer unimodular matrices induce homeomorphisms of R^2 / Z^2.
    # The same matrices describe their actions on integral H_1.
    moduli = range(2, 65)
    k = lcm(*moduli)
    h = ((1, 0), (0, 1))
    f = ((1, k), (0, 1))
    assert det(h) == det(f) == 1
    assert h != f
    agreement = sum(reduce_matrix(h, m) == reduce_matrix(f, m) for m in moduli)
    assert agreement == len(moduli) == 63
    assert reduce_matrix(h, k + 1) != reduce_matrix(f, k + 1)
    print('Both determinants are 1: h and f are torus homeomorphisms.')
    print(f'Unmarked witness h = identity; f sends (0, 1) to ({k}, 1) on integral H_1.')
    print('The integral H_1 maps differ, so h is not homotopic to f.')
    print(f'Exact agreement on H_1 modulo {agreement}/{len(moduli)} tested moduli (2 through 64).')
    print(f'Modulus {k + 1} distinguishes the two actions.')
    print('This is a mismatch between witness requirements, not a counterexample to the conjecture: f itself is a homeomorphism.')


if __name__ == '__main__':
    main()
