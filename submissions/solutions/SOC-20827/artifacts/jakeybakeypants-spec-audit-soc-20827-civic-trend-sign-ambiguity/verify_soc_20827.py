from fractions import Fraction as F
from itertools import product

PATTERNS = tuple(product((0, 1), repeat=2))


def response_law(prevalence, low, high):
    # The two survey items are independent conditional on the latent class.
    assert 0 < prevalence < 1 and 0 < low < high < 1
    law = {}
    for x, y in PATTERNS:
        positives = x + y
        law[(x, y)] = sum(
            weight * rate**positives * (1 - rate)**(2 - positives)
            for weight, rate in ((1 - prevalence, low), (prevalence, high))
        )
    assert sum(law.values()) == 1
    return law


def main():
    # Each row is latent prevalence, low-class endorsement, high-class endorsement.
    stable = ((F(2, 5), F(1, 5), F(4, 5)), (F(3, 5), F(1, 5), F(4, 5)))
    drift = ((F(3, 5), F(2, 25), F(17, 25)), (F(2, 5), F(8, 25), F(23, 25)))
    print('Exact observable probabilities, ordered as 00, 01, 10, 11:')
    for wave, (a, b) in enumerate(zip(stable, drift), 1):
        law_a, law_b = response_law(*a), response_law(*b)
        tv = sum(abs(law_a[k] - law_b[k]) for k in PATTERNS) / 2
        assert tv == 0
        print(f'Wave {wave}: {tuple(str(law_a[k]) for k in PATTERNS)}; total variation = {tv}')
    change_a = stable[1][0] - stable[0][0]
    change_b = drift[1][0] - drift[0][0]
    assert change_a == F(1, 5) and change_b == F(-1, 5)
    print(f'Stable calibration: {float(100 * change_a):+.0f} percentage points')
    print(f'Drifting calibration: {float(100 * change_b):+.0f} percentage points')
    print(f'Gap between the two latent trends: {float(100 * abs(change_a - change_b)):.0f} percentage points')


if __name__ == '__main__':
    main()
