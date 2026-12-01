from fractions import Fraction
from math import prod


def squared_norm(vector):
    return sum(entry * entry for entry in vector)


def main():
    n = 9
    identity = [[int(i == j) for j in range(n)] for i in range(n)]
    d9_basis = [row[:] for row in identity]
    d9_basis[-1] = [-1] * (n - 1) + [2]

    # The columns generate the even-coordinate-sum lattice. For any such x,
    # the first eight coefficients are x[:8] and the last is sum(x) // 2.
    d9_columns = list(zip(*d9_basis))
    assert all(sum(column) % 2 == 0 for column in d9_columns)

    # The signed coordinate vectors exhaust integer vectors of squared norm 1.
    unit_vectors = [tuple(sign * entry for entry in row)
                    for row in identity for sign in (-1, 1)]
    assert all(squared_norm(v) == 1 and sum(v) % 2 == 1 for v in unit_vectors)
    z9_min = squared_norm(identity[0])
    d9_min = squared_norm(d9_columns[0])
    assert (z9_min, d9_min) == (1, 2)

    powers = []
    for label, basis, minimum in [('Z^9', identity, z9_min), ('D_9', d9_basis, d9_min)]:
        assert all(basis[i][j] == 0 for i in range(n) for j in range(i + 1, n))
        gram_det = prod(basis[i][i] for i in range(n)) ** 2
        invariant_power = Fraction(minimum ** n, gram_det)
        powers.append(invariant_power)
        print(f'{label}: squared minimum = {minimum}, Gram determinant = {gram_det}, Hermite invariant^9 = {invariant_power}')

    assert powers == [Fraction(1), Fraction(128)]
    print('Refuted candidate gamma_9 = 1: gamma_9^9 >= 128 > 1.')


if __name__ == '__main__':
    main()
