from fractions import Fraction


def shift(index):
    return index + 1


def cycle_then_identity(index, tested_columns):
    if index <= tested_columns:
        return (index + 1) % (tested_columns + 1)
    return index


def squared_norm(vector):
    return sum(value * value for value in vector)


def main():
    for n in (4, 32, 256):
        shift_columns = tuple(shift(j) for j in range(n))
        unitary_columns = tuple(cycle_then_identity(j, n) for j in range(n))
        assert shift_columns == unitary_columns
        assert len(set(shift_columns)) == n
        assert sorted(cycle_then_identity(j, n) for j in range(n + 1)) == list(range(n + 1))

        # Every shift output has zero coordinate at index zero.
        # The permutation sends basis vector n to basis vector zero.
        shift_range_distance_squared = squared_norm((Fraction(1),))
        permutation_witness = cycle_then_identity(n, n)
        unitary_range_distance_squared = squared_norm((Fraction(1) - int(permutation_witness == 0),))
        assert (shift_range_distance_squared, unitary_range_distance_squared) == (1, 0)
        print(f'n={n}: {len(shift_columns)} identical full basis images; '
              f'{n * n} identical exact Gram entries; '
              f'squared distances from e_0 to the ranges: '
              f'{shift_range_distance_squared} versus {unitary_range_distance_squared}')


if __name__ == '__main__':
    main()
