from fractions import Fraction


def marginals(m):
    a = tuple(tuple(sum(m[2*i+k][2*j+k] for k in range(2))
                    for j in range(2)) for i in range(2))
    b = tuple(tuple(sum(m[2*k+i][2*k+j] for k in range(2))
                    for j in range(2)) for i in range(2))
    return a, b


def quadratic(m, v):
    return sum(v[i]*m[i][j]*v[j] for i in range(4) for j in range(4))


def analyze(m):
    # m is twice the density matrix in the 00, 01, 10, 11 basis.
    assert sum(m[i][i] for i in range(4)) == 2
    z = tuple(Fraction(m[i][i], 2) for i in range(4))
    xx = Fraction(sum(m[i][i ^ 3] for i in range(4)), 2)
    # The integer vector becomes the normalized Bell vector after division by sqrt(2).
    fidelity = Fraction(quadratic(m, (1, 0, 0, 1)), 4)
    return z, marginals(m), xx, fidelity


def main():
    # Bell numerator is v times its transpose; mixture numerator is the sum
    # of two computational-basis projectors. Both are positive semidefinite.
    v = (1, 0, 0, 1)
    bell = tuple(tuple(x*y for y in v) for x in v)
    mixture = tuple(tuple(int(i == j and i in (0, 3)) for j in range(4))
                    for i in range(4))
    expected_z = (Fraction(1, 2), 0, 0, Fraction(1, 2))
    identity = ((1, 0), (0, 1))
    print('Two exact target predicates, not a run of the pending adapter:')
    for name, matrix in (('Bell state', bell), ('separable mixture', mixture)):
        z, reduced, xx, fidelity = analyze(matrix)
        distribution_pass = z == expected_z and reduced == (identity, identity)
        bell_pass = fidelity == 1
        assert distribution_pass
        assert (xx, fidelity, bell_pass) == ((1, 1, True) if name == 'Bell state' else (0, Fraction(1, 2), False))
        print(f'{name}: Z-basis probabilities={tuple(map(str, z))}; both marginals=I/2; XX={xx}; Bell fidelity={fidelity}; distribution pass={distribution_pass}; Bell-state pass={bell_pass}')
    print('Same exact distribution and marginals, but an exact Bell-fidelity gap of 1/2.')


if __name__ == '__main__':
    main()
