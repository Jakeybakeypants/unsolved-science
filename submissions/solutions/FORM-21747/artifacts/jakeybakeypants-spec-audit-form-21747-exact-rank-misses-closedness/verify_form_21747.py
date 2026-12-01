from fractions import Fraction


def triangular_determinant(rows):
    result = 1
    for i, row in enumerate(rows):
        assert all(value == 0 for value in row[:i])
        result *= row[i]
    return result


def main():
    for n in (8, 32, 128, 256):
        # Each row is a finitely supported sequence in real l2.
        rows = [[int(j >= i) for j in range(n)] for i in range(n)]
        determinant = triangular_determinant(rows)
        assert determinant == 1
        # x has coordinates 2**(-k), starting at k = 1.
        # The geometric series gives its exact squared norm and tail.
        prefix_norm_squared = sum(Fraction(1, 4**k) for k in range(1, n + 1))
        tail_norm_squared = Fraction(1, 3 * 4**n)
        assert prefix_norm_squared + tail_norm_squared == Fraction(1, 3)
        assert 0 < tail_norm_squared < Fraction(1, 2**(2*n))
        assert Fraction(1, 2**(n + 1)) > 0
        print(f'n={n}: determinant={determinant} and rank={n} in both c00 and l2')
        print(f'  squared distance from truncation to x: 1/(3*4^{n}) < 2^(-{2*n})')
    print('The limit x has a positive coordinate at every index and lies outside c00.')
    print('Every finite coordinate section agrees, but c00 minus zero is not spaceable.')
    print('Baire proof: a closed subspace inside c00 is a countable union of its closed finite-dimensional coordinate sections. One section has interior in the subspace, so it equals the subspace.')
    print('By contrast, l2 minus zero is spaceable with closed witness l2 itself.')


if __name__ == '__main__':
    main()
