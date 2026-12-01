from fractions import Fraction


def relu(value):
    return max(Fraction(0), value)


def main():
    grid = [Fraction(i, 64) for i in range(65)]
    left, right = max(zip(grid, grid[1:]), key=lambda pair: pair[1] - pair[0])
    middle = (left + right) / 2

    def network(x):
        return relu(x - left) - 2 * relu(x - middle) + relu(x - right)

    # The target is the zero function. All arithmetic is rational.
    grid_error = sum((network(x) ** 2 for x in grid), Fraction(0)) / len(grid)
    witness_error = network(middle)

    # Integrate the square of each affine segment over the unit interval.
    knots = sorted({Fraction(0), left, middle, right, Fraction(1)})
    population_error = Fraction(0)
    for start, end in zip(knots, knots[1:]):
        a, b = network(start), network(end)
        population_error += (end - start) * (a * a + a * b + b * b) / 3

    assert grid_error == 0
    assert witness_error == Fraction(1, 128)
    assert population_error == Fraction(1, 3145728)
    print(f'Exact mean squared error on {len(grid)} grid inputs: {grid_error}')
    print(f'Absolute error at input {middle}: {witness_error}')
    print(f'Exact mean squared error under uniform inputs on [0, 1]: {population_error}')


if __name__ == '__main__':
    main()
