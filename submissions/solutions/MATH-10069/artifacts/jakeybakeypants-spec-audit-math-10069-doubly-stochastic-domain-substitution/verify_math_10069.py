from fractions import Fraction
from itertools import permutations
from math import factorial, prod


def permanent(matrix):
    n = len(matrix)
    return sum(prod(matrix[i][j] for i, j in enumerate(order))
               for order in permutations(range(n)))


def main():
    for n in range(2, 7):
        row_sums = (Fraction(3, 2), Fraction(1, 2)) + (Fraction(1),) * (n - 2)
        matrix = tuple((row_sum / n,) * n for row_sum in row_sums)
        column_sums = tuple(map(sum, zip(*matrix)))
        uniform = tuple((Fraction(1, n),) * n for _ in range(n))
        baseline = Fraction(factorial(n), n ** n)
        per = permanent(matrix)
        objective = prod(row_sums) + prod(column_sums) - per
        bound = 2 - baseline

        assert all(entry > 0 for row in matrix for entry in row)
        assert tuple(map(sum, matrix)) == row_sums
        assert sum(column_sums) == n and column_sums == (1,) * n
        assert row_sums != (1,) * n
        assert permanent(uniform) == baseline
        assert per == 3 * baseline / 4 < baseline
        assert bound - objective == (1 - baseline) / 4 > 0

        print(f'n={n} total={sum(column_sums)} row_sums={tuple(map(str, row_sums))} '
              f'permanent={per} uniform_permanent={baseline} ratio={per / baseline} '
              f'objective_gap={bound - objective} '
              f'full_dimension={n*n - 1} restricted_dimension={(n - 1)**2}')

    print('Every witness satisfies the total-sum constraint and falls outside the doubly stochastic domain. Its permanent is exactly 25% below the restricted lower bound.')


if __name__ == '__main__':
    main()
