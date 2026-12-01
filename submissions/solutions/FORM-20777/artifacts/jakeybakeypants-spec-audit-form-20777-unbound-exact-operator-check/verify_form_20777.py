from itertools import product


def multiply(a, b):
    return tuple(sum(a[2 * i + k] * b[2 * k + j] for k in range(2))
                 for i, j in product(range(2), repeat=2))


def commutator(a, x):
    return tuple(p - q for p, q in zip(multiply(a, x), multiply(x, a)))


def adjoint(a):
    return (a[0], a[2], a[1], a[3])


def main():
    basis = tuple(tuple(int(i == j) for i in range(4)) for j in range(4))
    e11, e12, e21, e22 = basis
    diagonal = e11
    nilpotent = e12
    diagonal_image = tuple(commutator(diagonal, x) for x in basis)
    nilpotent_image = tuple(commutator(nilpotent, x) for x in basis)
    zero = (0, 0, 0, 0)
    assert diagonal_image == (zero, e12, tuple(-v for v in e21), zero)
    assert nilpotent_image == (tuple(-v for v in e12), zero, (1, 0, 0, -1), e12)
    witness = commutator(nilpotent, e22)
    witness_adjoint = adjoint(witness)
    assert witness == e12 and witness_adjoint == e21
    assert all(column[2] == 0 for column in nilpotent_image)
    assert witness_adjoint[2] == 1
    assert all(column[0] + column[3] == 0 for column in diagonal_image + nilpotent_image)
    print('diag(1,0): commutator range has rank 2 and is adjoint-invariant')
    print('E12: commutator range has rank 2 and is not adjoint-invariant')
    print('Exact obstruction: lower-left entry is 0 throughout the E12 commutator range and 1 in the witness adjoint')
    print('Both operators have zero commutator trace on all four matrix units, hence on every complex 2-by-2 matrix')


if __name__ == '__main__':
    main()
