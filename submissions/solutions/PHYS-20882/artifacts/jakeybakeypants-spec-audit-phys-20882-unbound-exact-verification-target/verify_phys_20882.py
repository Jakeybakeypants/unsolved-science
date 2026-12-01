from fractions import Fraction
from math import prod


def main():
    grid = tuple(Fraction(i, 64) for i in range(65))
    held_out = Fraction(65, 128)
    assert held_out not in grid

    def vanishing_polynomial(x):
        return prod(x - node for node in grid)

    scale = vanishing_polynomial(held_out)
    assert scale != 0

    def baseline(x):
        return Fraction(1), Fraction(0)

    def alternative(x):
        t = vanishing_polynomial(x) / scale
        denominator = 1 + t * t
        return (1 - t * t) / denominator, 2 * t / denominator

    # The pair (a, b) encodes a symmetric two-channel S matrix
    # with diagonal a and off-diagonal i*b. Unitarity reduces to
    # (1 - t^2)^2 + 4*t^2 = (1 + t^2)^2 for every real t.
    for x in (*grid, held_out):
        for model in (baseline, alternative):
            a, b = model(x)
            assert a * a + b * b == 1

    grid_error = max(abs(u - v) for x in grid for u, v in zip(baseline(x), alternative(x)))
    baseline_transition = baseline(held_out)[1] ** 2
    alternative_transition = alternative(held_out)[1] ** 2
    gap = abs(alternative_transition - baseline_transition)
    assert grid_error == 0 and gap == 1
    print(f'Exact full-matrix comparisons: {len(grid)} energies, maximum entry error = {grid_error}')
    print(f'Held-out energy {held_out}: transition probabilities {baseline_transition} versus {alternative_transition}')
    print(f'Probability gap = {gap}, the largest possible; both models are unitary at all real energies.')
    print('Specification counterexample only: the grid is illustrative and no official verifier is invoked.')


if __name__ == '__main__':
    main()
