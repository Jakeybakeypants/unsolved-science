from fractions import Fraction
from math import comb


def binomial_pmf(n, p):
    return tuple(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1))


def main():
    # Each arm specifies true incidence and recording sensitivity.
    # Assume random assignment, independent outcomes, and zero false positives.
    control = (Fraction(1, 5), Fraction(1, 2))
    worlds = {
        'Benefit': (Fraction(1, 10), Fraction(1, 2)),
        'Harm': (Fraction(2, 5), Fraction(1, 8)),
    }
    n = 20
    laws = {}
    recorded_effects = {}
    true_effects = {}
    for name, treated in worlds.items():
        p_control = control[0] * control[1]
        p_treated = treated[0] * treated[1]
        control_pmf = binomial_pmf(n, p_control)
        treated_pmf = binomial_pmf(n, p_treated)
        laws[name] = tuple(a * b for a in control_pmf for b in treated_pmf)
        recorded_effects[name] = p_treated - p_control
        true_effects[name] = treated[0] - control[0]
        print(f'{name}: recorded control={p_control}, treated={p_treated}, recorded risk difference={recorded_effects[name]}, true risk difference={true_effects[name]}')

    assert all(sum(law) == 1 for law in laws.values())
    distance = sum(abs(a - b) for a, b in zip(laws['Benefit'], laws['Harm'])) / 2
    assert distance == 0
    assert recorded_effects['Benefit'] == recorded_effects['Harm'] == Fraction(-1, 20)
    assert true_effects['Benefit'] == Fraction(-1, 10)
    assert true_effects['Harm'] == Fraction(1, 5)
    print(f'Exact total variation across all {len(laws["Benefit"])} pairs of recorded counts: {distance}')
    print('The same 50% reduction in recorded risk is compatible with a 10-point reduction or a 20-point increase in true incidence.')


if __name__ == '__main__':
    main()
