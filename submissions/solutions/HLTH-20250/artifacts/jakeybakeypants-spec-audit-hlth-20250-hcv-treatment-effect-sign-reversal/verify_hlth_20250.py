from fractions import Fraction
from math import sqrt

# Synthetic counts by pretreatment risk stratum, ordered by regimen A and B.
allocation = ((800, 100), (200, 900))


def evaluate(svr_percent):
    observed = []
    for arm in range(2):
        count = sum(row[arm] for row in allocation)
        successes = sum(
            Fraction(weights[arm] * rates[arm], 100)
            for weights, rates in zip(allocation, svr_percent)
        )
        assert successes.denominator == 1
        observed.append((int(successes), count - int(successes)))

    population = sum(sum(row) for row in allocation)
    causal_difference = sum(
        Fraction(sum(weights), population) * Fraction(rates[0] - rates[1], 100)
        for weights, rates in zip(allocation, svr_percent)
    )
    return tuple(observed), causal_difference


# Each world's stratum-specific rates are causal response probabilities.
# Allocation is independent of potential outcomes within each stratum.
benefit_table, benefit_effect = evaluate(((90, 80), (90, 80)))
harm_table, harm_effect = evaluate(((94, 98), (74, 78)))
assert benefit_table == harm_table == ((900, 100), (800, 200))
assert benefit_effect == Fraction(1, 10)
assert harm_effect == Fraction(-1, 25)

(a_success, a_failure), (b_success, b_failure) = benefit_table
a_n, b_n = a_success + a_failure, b_success + b_failure
p_a, p_b = a_success / a_n, b_success / b_n
crude = p_a - p_b
margin = 1.96 * sqrt(p_a * (1 - p_a) / a_n + p_b * (1 - p_b) / b_n)
print(f'Both worlds: regimen A {a_success}/{a_n} and regimen B {b_success}/{b_n} achieved SVR12.')
print(f'Crude risk difference: {100 * crude:+.1f} percentage points (95% Wald CI {100 * (crude - margin):+.1f} to {100 * (crude + margin):+.1f}).')
print(f'Causal risk difference in the benefit world: {100 * benefit_effect:+.1f} percentage points.')
print(f'Causal risk difference in the harm world: {100 * harm_effect:+.1f} percentage points.')