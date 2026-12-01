from fractions import Fraction
from math import expm1


def characterize(k_ab, k_ba, lag):
    total = k_ab + k_ba
    pi = (k_ba / total, k_ab / total)
    assert sum(pi) == 1
    assert pi[0] * k_ab == pi[1] * k_ba
    mfpt_ab = 1 / k_ab
    p_ab = float(pi[1]) * -expm1(-float(total * lag))
    return pi, mfpt_ab, p_ab


def main():
    lag = 10
    fast = characterize(Fraction(1, 10), Fraction(1, 5), lag)
    slow = characterize(Fraction(1, 1000), Fraction(1, 500), lag)
    reference = (Fraction(2, 3), Fraction(1, 3))
    errors = [sum(abs(p - q) for p, q in zip(model[0], reference)) / 2
              for model in (fast, slow)]
    ratio = slow[1] / fast[1]
    lag_gap = fast[2] - slow[2]
    assert errors == [0, 0]
    assert ratio == 100
    assert lag_gap > 0.30
    print('Exact equilibrium populations for both models:', *reference)
    print('Equilibrium total variation errors, fast and slow:', *errors)
    print('Mean A-to-B first-passage times, fast and slow:', fast[1], slow[1])
    print('Slow-to-fast first-passage time ratio:', ratio)
    print(f'P(B at time {lag} | A at time 0): fast={fast[2]:.6f}, slow={slow[2]:.6f}')
    print(f'Absolute finite-lag probability gap: {lag_gap:.6f}')
    print('An exact basin-population check cannot identify the kinetic timescale.')


if __name__ == '__main__':
    main()
