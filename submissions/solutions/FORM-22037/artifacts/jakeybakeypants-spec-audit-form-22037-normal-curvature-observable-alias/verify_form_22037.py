from fractions import Fraction


def determinant(matrix):
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


def trace(matrix):
    return matrix[0][0] + matrix[1][1]


def product_entry(left, right, row, column):
    return sum(left[row][k] * right[k][column] for k in range(2))


def observables(first, second):
    shapes = (first, second)
    signatures = tuple((trace(shape), determinant(shape)) for shape in shapes)
    rho = sum(determinant(shape) for shape in shapes)
    mean_squared = sum(Fraction(trace(shape), 2) ** 2 for shape in shapes)
    rho_perp = abs(product_entry(first, second, 0, 1) - product_entry(second, first, 0, 1))
    return signatures, rho, mean_squared, rho_perp


def main():
    diagonal = ((1, 0), (0, -1))
    off_diagonal = ((0, 1), (1, 0))
    commuting = observables(diagonal, diagonal)
    noncommuting = observables(diagonal, off_diagonal)
    assert commuting[:3] == noncommuting[:3] == (((0, -1), (0, -1)), -2, 0)
    assert (commuting[3], noncommuting[3]) == (0, 2)
    for label, values in (('commuting', commuting), ('noncommuting', noncommuting)):
        signatures, rho, mean_squared, rho_perp = values
        slack = mean_squared - rho - rho_perp
        print(f'{label}: trace/determinant pairs={signatures}, rho={rho}, |H|^2={mean_squared}, rho_perp={rho_perp}, inequality slack={slack}')
    assert commuting[2] - commuting[1] - commuting[3] == 2
    assert noncommuting[2] - noncommuting[1] - noncommuting[3] == 0
    print('An exact zero-normal-curvature surrogate reports slack 2 in both cases and misses the equality case.')


if __name__ == '__main__':
    main()
