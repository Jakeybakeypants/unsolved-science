from fractions import Fraction


def effects(strata):
    pooled_counts = tuple(sum(column) for column in zip(*strata))
    intervention_successes, intervention_total, comparison_successes, comparison_total = pooled_counts
    pooled_effect = Fraction(intervention_successes, intervention_total) - Fraction(comparison_successes, comparison_total)
    stratum_effects = tuple(Fraction(a, b) - Fraction(c, d) for a, b, c, d in strata)
    equal_weight_effect = sum(stratum_effects) / len(stratum_effects)
    return pooled_counts, pooled_effect, stratum_effects, equal_weight_effect


# Synthetic counts for a binary learning outcome in two baseline proficiency strata.
# Each row gives intervention successes and total, then comparison successes and total.
scenarios = {
    'lower scores in both strata': ((81, 90, 10, 10), (1, 10, 18, 90)),
    'higher scores in both strata': ((75, 90, 5, 10), (7, 10, 23, 90)),
}
negative, positive = (effects(rows) for rows in scenarios.values())
assert negative[:2] == positive[:2] == ((82, 100, 28, 100), Fraction(54, 100))
assert all(effect < 0 for effect in negative[2])
assert all(effect > 0 for effect in positive[2])
assert negative[3] == Fraction(-1, 10)
assert positive[3] == Fraction(7, 18)

for label, rows in scenarios.items():
    counts, pooled, within, standardized = effects(rows)
    a, b, c, d = counts
    print(label)
    print(f'  Pooled rates: {a}/{b} vs {c}/{d}; difference {pooled * 100:+} pp' if pooled.denominator == 1 else f'  Pooled rates: {a}/{b} vs {c}/{d}; difference {float(pooled) * 100:+.2f} pp')
    print('  Stratum differences (pp):', ', '.join(f'{float(effect) * 100:+.2f}' for effect in within))
    print(f'  Equal-weight standardized difference: {float(standardized) * 100:+.2f} pp')
print('Identical pooled counts leave the sign of the standardized difference unidentified.')
