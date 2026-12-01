from fractions import Fraction


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def subtract(x, y):
    return tuple(a - b for a, b in zip(x, y))


def hilbert_norm_squared(x):
    return sum(a * a for a in x)


def extended_norm_squared(x):
    return max(hilbert_norm_squared(x[:-1]), x[-1] ** 2)


def parallelogram_residual(norm_squared, x, y):
    return (norm_squared(add(x, y)) + norm_squared(subtract(x, y))
            - 2 * norm_squared(x) - 2 * norm_squared(y))


def main():
    values = tuple(Fraction(i, 2) for i in range(-4, 5))
    section = tuple((a, b, Fraction(0)) for a in values for b in values)
    checked = 0
    for x in section:
        for y in section:
            assert parallelogram_residual(hilbert_norm_squared, x, y) == 0
            assert parallelogram_residual(extended_norm_squared, x, y) == 0
            checked += 1

    x = (Fraction(1), Fraction(0), Fraction(0))
    y = (Fraction(0), Fraction(0), Fraction(1))
    hilbert_residual = parallelogram_residual(hilbert_norm_squared, x, y)
    extended_residual = parallelogram_residual(extended_norm_squared, x, y)
    assert checked == 6561
    assert hilbert_residual == 0
    assert extended_residual == -2
    print(f'Exact checks on the shared subspace: {checked} pairs passed for each norm')
    print(f'Outside-subspace residuals: Euclidean = {hilbert_residual}, extended = {extended_residual}')
    print('The norms agree on the entire tested subspace because the last coordinate is zero there.')


if __name__ == '__main__':
    main()
