from fractions import Fraction as F
from itertools import product


def born_probability(state, amplitudes):
    return sum(state[i][j] * amplitudes[i] * amplitudes[j]
               for i, j in product(range(4), repeat=2))


def joint_distribution(state, basis):
    return [born_probability(state, [left[i] * right[j]
                                     for i, j in product(range(2), repeat=2)])
            for left, right in product(basis, repeat=2)]


def total_variation(first, second):
    return sum(abs(a - b) for a, b in zip(first, second)) / 2


def main():
    half = F(1, 2)
    bell = [[half if i in (0, 3) and j in (0, 3) else F(0)
             for j in range(4)] for i in range(4)]
    mixture = [[half if i == j and i in (0, 3) else F(0)
                for j in range(4)] for i in range(4)]
    z_vectors = ((1, 0), (0, 1))
    bell_z = joint_distribution(bell, z_vectors)
    mix_z = joint_distribution(mixture, z_vectors)

    # Tensor products of two normalized X eigenvectors have amplitudes of magnitude 1/2.
    x_vectors = ((1, 1), (1, -1))
    x_amplitudes = [[half * left[i] * right[j]
                     for i, j in product(range(2), repeat=2)]
                    for left, right in product(x_vectors, repeat=2)]
    bell_x = [born_probability(bell, vector) for vector in x_amplitudes]
    mix_x = [born_probability(mixture, vector) for vector in x_amplitudes]

    assert bell_z == mix_z == [half, 0, 0, half]
    assert bell_x == [half, 0, 0, half]
    assert mix_x == [F(1, 4)] * 4
    assert total_variation(bell_z, mix_z) == 0
    assert total_variation(bell_x, mix_x) == half
    print(f'Exact Z/Z joint total variation: {total_variation(bell_z, mix_z)}')
    print(f'Exact X/X joint total variation: {total_variation(bell_x, mix_x)}')
    print(f'X/X equal outcomes: Bell state {bell_x[0] + bell_x[3]}, classical mixture {mix_x[0] + mix_x[3]}')


if __name__ == '__main__':
    main()
