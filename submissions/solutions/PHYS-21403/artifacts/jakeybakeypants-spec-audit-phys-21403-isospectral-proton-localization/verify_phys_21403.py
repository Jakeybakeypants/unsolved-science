from fractions import Fraction


def outer(vector):
    return [[left * right for right in vector] for left in vector]


def multiply(left, right):
    return [[sum(a * b for a, b in zip(row, column))
             for column in zip(*right)] for row in left]


def trace(matrix):
    return sum(matrix[i][i] for i in range(3))


def make_model(edge, center):
    ground = outer((edge, center, edge))
    odd = [[Fraction(1, 2), 0, Fraction(-1, 2)],
           [0, 0, 0],
           [Fraction(-1, 2), 0, Fraction(1, 2)]]
    other_even = [[int(i == j) - ground[i][j] - odd[i][j]
                   for j in range(3)] for i in range(3)]
    spectrum = (-1, 1, 2)
    projectors = (ground, other_even, odd)
    zero = [[0] * 3 for _ in range(3)]
    hamiltonian = [[sum(energy * projector[i][j]
                        for energy, projector in zip(spectrum, projectors))
                    for j in range(3)] for i in range(3)]
    for index, (energy, projector) in enumerate(zip(spectrum, projectors)):
        assert projector == [list(row) for row in zip(*projector)]
        assert trace(projector) == 1
        for other_index, other in enumerate(projectors):
            expected = projector if index == other_index else zero
            assert multiply(projector, other) == expected
        assert multiply(hamiltonian, projector) == [
            [energy * entry for entry in row] for row in projector]
    assert hamiltonian == [row[::-1] for row in hamiltonian[::-1]]
    return hamiltonian, spectrum, ground[1][1]


def main():
    first, first_spectrum, first_center = make_model(Fraction(2, 3), Fraction(1, 3))
    second, second_spectrum, second_center = make_model(Fraction(4, 9), Fraction(7, 9))
    assert first != second
    assert first_spectrum == second_spectrum == (-1, 1, 2)
    assert first_center == Fraction(1, 9)
    assert second_center == Fraction(49, 81)
    assert first_center < Fraction(1, 2) < second_center
    print(f'Exact spectrum of both reflection-symmetric Hamiltonians: {first_spectrum}')
    print(f'Ground-state central-site probabilities: {first_center} and {second_center}')
    print(f'Exact probability difference: {second_center - first_center}')
    print('The two models give opposite answers to whether the proton is more likely in the center than on the outer sites combined.')


if __name__ == '__main__':
    main()
