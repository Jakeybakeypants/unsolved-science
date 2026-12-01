from collections import Counter
from fractions import Fraction


def population(treated_baseline, control_under_treatment):
    return [
        (1, int(i < treated_baseline), int(i < 60)) for i in range(100)
    ] + [
        (0, int(i < 40), int(i < control_under_treatment)) for i in range(100)
    ]


def observed_table(units):
    return Counter((treatment, y1 if treatment else y0) for treatment, y0, y1 in units)


def average_causal_effect(units):
    return Fraction(sum(y1 - y0 for _, y0, y1 in units), len(units))


def main():
    positive = population(40, 60)
    negative = population(80, 20)
    observed = observed_table(positive)
    assert observed == observed_table(negative)
    assert observed == {(1, 1): 60, (1, 0): 40, (0, 1): 40, (0, 0): 60}
    observed_gap = Fraction(observed[1, 1] - observed[0, 1], 100)
    positive_effect = average_causal_effect(positive)
    negative_effect = average_causal_effect(negative)
    assert observed_gap == positive_effect == -negative_effect == Fraction(1, 5)
    print('Shared observed counts (policy, adoption):', sorted(observed.items()))
    print(f'Shared observed adoption gap: {100 * float(observed_gap):+.0f} percentage points')
    print(f'World A average causal effect: {100 * float(positive_effect):+.0f} percentage points')
    print(f'World B average causal effect: {100 * float(negative_effect):+.0f} percentage points')
    print('The same observable data support opposite causal signs without identifying assumptions.')


if __name__ == '__main__':
    main()
