from fractions import Fraction as Q


def born_probability(state, projector):
    return sum(state[i] * projector[i][j] * state[j]
               for i in range(2) for j in range(2))


def main():
    state = (1, 0)
    half = Q(1, 2)
    z_plus = ((1, 0), (0, 0))
    x_plus = ((half, half), (half, half))
    claimed = Q(1)
    p_z = born_probability(state, z_plus)
    p_x = born_probability(state, x_plus)
    assert p_z == claimed and p_x == half
    assert abs(p_z - p_x) == half
    print(f'Exact check with a submission-selected Z projector: {p_z == claimed} (p={p_z})')
    print(f'Exact check of the same claim with an X projector: {p_x == claimed} (p={p_x})')
    print(f'Difference between the two observables: {abs(p_z - p_x)}')


if __name__ == '__main__':
    main()
