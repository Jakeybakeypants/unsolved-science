from fractions import Fraction as F
from itertools import product


def bernoulli(value, probability):
    return probability if value else 1 - probability


def observed(p_r, p_y):
    return {
        (r, y): sum(F(1, 2) * bernoulli(r, p_r(u)) * bernoulli(y, p_y(r, u))
                    for u in (0, 1))
        for r, y in product((0, 1), repeat=2)
    }


def interventional(p_y):
    return tuple(sum(F(1, 2) * p_y(r, u) for u in (0, 1)) for r in (0, 1))


def main():
    # One synthetic migration-background stratum. R is a binary exposure,
    # Y is educational attainment, and U is an unmeasured background factor.
    # Each model uses independent Bernoulli draws conditional on its parents.
    p_r_a = lambda u: F(1, 2)
    p_y_a = lambda r, u: F(1, 4) + F(1, 2) * r
    p_r_b = lambda u: F(1, 8) + F(3, 4) * u
    p_y_b = lambda r, u: F(7, 48) + F(5, 6) * u - F(1, 8) * r
    a = observed(p_r_a, p_y_a)
    b = observed(p_r_b, p_y_b)
    assert all(0 < p_r_b(u) < 1 for u in (0, 1))
    assert all(0 < p_y_b(r, u) < 1 for r, u in product((0, 1), repeat=2))
    assert a == b and sum(a.values()) == 1
    print('Joint probabilities (R, Y):   A   B')
    for key in a:
        print(key, str(a[key]), str(b[key]))
    tv = sum(abs(a[key] - b[key]) for key in a) / 2
    print('Observational total variation:', tv)
    for name, joint, p_y in [('A', a, p_y_a), ('B', b, p_y_b)]:
        q = tuple(joint[r, 1] / (joint[r, 0] + joint[r, 1]) for r in (0, 1))
        brier = sum(mass * (q[r] - y) ** 2 for (r, y), mass in joint.items())
        do0, do1 = interventional(p_y)
        effect = do1 - do0
        assert q == (F(1, 4), F(3, 4)) and brier == F(3, 16)
        assert effect == (F(1, 2) if name == 'A' else -F(1, 8))
        print(f'{name}: observational risk difference={q[1] - q[0]}, Bayes Brier={brier}, interventional risks={do0},{do1}, causal risk difference={effect}')


if __name__ == '__main__':
    main()
