from math import factorial, prod


def perturbation(y):
    return prod((y - root) ** 2 for root in range(-4, 6))


def baseline(x, y):
    return x, 1


def impostor(x, y):
    p = perturbation(y)
    return x * (1 + p), 1 + p


def residual(candidate, x, y):
    value, derivative_x = candidate(x, y)
    shifted, _ = candidate(x, y + 1)
    return derivative_x ** 2 + (shifted - value) ** 2 - 1


def main():
    grid = [(x, y) for x in range(-4, 5) for y in range(-4, 5)]
    for x, y in grid:
        assert baseline(x, y) == impostor(x, y)
        assert baseline(x, y + 1) == impostor(x, y + 1)
    for name, candidate in [('true solution', baseline), ('impostor', impostor)]:
        errors = [abs(residual(candidate, x, y)) for x, y in grid]
        assert max(errors) == 0
        print(f'{name}: {len(errors)}/{len(grid)} exact grid checks passed; max residual = {max(errors)}')
    witness = (1, 5)
    truth = residual(baseline, *witness)
    failure = residual(impostor, *witness)
    assert truth == 0 and failure == factorial(10) ** 4
    print(f'Exact residual at {witness}: true solution = {truth}; impostor = {failure}')


if __name__ == '__main__':
    main()
