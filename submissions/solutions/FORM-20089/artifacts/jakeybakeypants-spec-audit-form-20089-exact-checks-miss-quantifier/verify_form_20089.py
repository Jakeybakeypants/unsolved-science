from fractions import Fraction
from itertools import permutations, product
from math import prod


def permanent(matrix):
    indices = range(len(matrix))
    return sum(prod(matrix[i][p[i]] for i in indices) for p in permutations(indices))


def multiply(a, b):
    indices = range(len(a))
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in indices) for j in indices) for i in indices)


def main():
    n = 4
    indices = range(n)
    matrices = [tuple(tuple(int(j == p[i]) for j in indices) for i in indices)
                for p in permutations(indices)]
    passed = sum(permanent(multiply(a, b)) == permanent(a) * permanent(b)
                 for a, b in product(matrices, repeat=2))
    total = len(matrices) ** 2
    assert passed == total == 576
    print(f'Multiplicativity on all ordered pairs of 4x4 permutation matrices: {passed}/{total} exact checks pass')

    uniform = tuple(tuple(Fraction(1, n) for j in indices) for i in indices)
    assert all(value > 0 for row in uniform for value in row)
    assert all(sum(row) == 1 for row in uniform)
    assert all(sum(column) == 1 for column in zip(*uniform))
    square = multiply(uniform, uniform)
    assert square == uniform
    lhs = permanent(square)
    rhs = permanent(uniform) ** 2
    assert lhs == Fraction(3, 32) and rhs == Fraction(9, 1024) and lhs != rhs
    print(f'Same-size positive doubly stochastic counterexample: per(U*U) = {lhs}, per(U)^2 = {rhs}, gap = {lhs - rhs}')


if __name__ == '__main__':
    main()
