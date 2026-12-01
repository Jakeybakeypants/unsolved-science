from fractions import Fraction
from math import prod


def main():
    grid = [Fraction(i, 64) for i in range(65)]
    hidden = Fraction(1, 128)

    def polynomial(x):
        return prod(x - node for node in grid)

    scale = polynomial(hidden)
    assert scale != 0

    def baseline(x):
        return Fraction(1)

    def alternative(x):
        return (1 - polynomial(x) / scale) ** 2

    def minimum_vi_residual(operator, x):
        value = operator(x)
        return min(value * (0 - x), value * (1 - x))

    matches = sum(baseline(x) == alternative(x) for x in grid)
    baseline_grid_solutions = [x for x in grid if minimum_vi_residual(baseline, x) >= 0]
    alternative_grid_solutions = [x for x in grid if minimum_vi_residual(alternative, x) >= 0]
    baseline_hidden = minimum_vi_residual(baseline, hidden)
    alternative_hidden = minimum_vi_residual(alternative, hidden)
    assert matches == len(grid)
    assert baseline_grid_solutions == alternative_grid_solutions == [Fraction(0)]
    assert baseline_hidden == -hidden and alternative_hidden == 0
    print(f'Identical exact operator evaluations: {matches}/{len(grid)}')
    print('On-grid solutions with the inequality tested over the full interval: {0} for both')
    print(f'Off-grid point {hidden}, exact minimum VI residual: {baseline_hidden} vs {alternative_hidden}')
    print('Baseline solution set is {0}; alternative has at least two solutions.')


if __name__ == '__main__':
    main()
