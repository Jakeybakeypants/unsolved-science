from fractions import Fraction
from math import lcm


def phase_value(frequency, x):
    # exp(2*pi*i*frequency*x) is exactly +1 or -1 at the points used here.
    half_turns = 2 * frequency * x
    assert half_turns.denominator == 1
    return 1 if half_turns.numerator % 2 == 0 else -1


def exact_integral(frequency):
    if frequency == 0:
        return Fraction(1)
    # For nonzero integer k, the integral is the endpoint difference
    # of exp(2*pi*i*k*x) divided by 2*pi*i*k. Its numerator is zero.
    numerator = phase_value(frequency, Fraction(1)) - phase_value(frequency, Fraction(0))
    assert numerator == 0
    return Fraction(0)


def main():
    sizes = (4, 8, 16, 32, 5, 7, 9)
    grids = [tuple(Fraction(2 * j + 1, 2 * n) for j in range(n)) for n in sizes]
    nodes = set().union(*grids)
    alias_frequency = lcm(*(x.denominator for x in nodes))
    assert alias_frequency > 0
    print(f'Alias frequency: {alias_frequency}; distinct sample nodes: {len(nodes)}')
    for n, grid in zip(sizes, grids):
        baseline = tuple(phase_value(0, x) for x in grid)
        alias = tuple(phase_value(alias_frequency, x) for x in grid)
        assert baseline == alias
        baseline_score = Fraction(sum(baseline), n)
        alias_score = Fraction(sum(alias), n)
        assert baseline_score == alias_score == 1
        print(f'Midpoint grid n={n}: exact scores {baseline_score} and {alias_score}')
    baseline_integral = exact_integral(0)
    alias_integral = exact_integral(alias_frequency)
    absolute_error = abs(alias_score - alias_integral)
    assert baseline_integral == 1 and alias_integral == 0 and absolute_error == 1
    print(f'Exact Henstock-Kurzweil integrals: {baseline_integral} and {alias_integral}')
    print(f'Absolute quadrature error for the alias: {absolute_error}')
    new_node = Fraction(1, 2 * alias_frequency)
    assert new_node not in nodes
    assert phase_value(0, new_node) == 1 and phase_value(alias_frequency, new_node) == -1
    print(f'At the additional node {new_node}, exact values are +1 and -1')


if __name__ == '__main__':
    main()
