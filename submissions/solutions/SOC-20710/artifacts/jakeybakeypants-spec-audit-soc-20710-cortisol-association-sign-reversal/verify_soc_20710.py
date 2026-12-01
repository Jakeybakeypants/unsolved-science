from fractions import Fraction

# Each entry is (PTSD cases, total) in a synthetic cohort.
# The same counts apply separately at each of two neuroticism levels.
counts = {
    ('lower trauma', 'lower cortisol'): (8, 80),
    ('lower trauma', 'higher cortisol'): (1, 20),
    ('higher trauma', 'lower cortisol'): (14, 20),
    ('higher trauma', 'higher cortisol'): (48, 80),
}
trauma_levels = ('lower trauma', 'higher trauma')
cortisol_levels = ('lower cortisol', 'higher cortisol')
neuroticism_levels = ('lower neuroticism', 'higher neuroticism')


def pooled_risk(cortisol):
    cells = [counts[trauma, cortisol] for trauma in trauma_levels
             for _ in neuroticism_levels]
    return Fraction(sum(cases for cases, _ in cells),
                    sum(total for _, total in cells))


lower, higher = cortisol_levels
pooled = pooled_risk(higher) - pooled_risk(lower)
cohort_size = len(neuroticism_levels) * sum(total for _, total in counts.values())
standardized = Fraction(0)
print(f'Synthetic cohort size: {cohort_size}')
print(f'Pooled PTSD risks: lower cortisol {pooled_risk(lower):.1%}, '
      f'higher cortisol {pooled_risk(higher):.1%}')
print(f'Pooled higher-minus-lower risk difference: {100 * pooled:+.1f} pp')
for trauma in trauma_levels:
    for neuroticism in neuroticism_levels:
        high_cell = counts[trauma, higher]
        low_cell = counts[trauma, lower]
        difference = Fraction(*high_cell) - Fraction(*low_cell)
        weight = Fraction(high_cell[1] + low_cell[1], cohort_size)
        standardized += weight * difference
        print(f'{trauma}, {neuroticism}: {100 * difference:+.1f} pp')
        assert difference < 0

print(f'Risk difference standardized to the cohort trauma and neuroticism mix: '
      f'{100 * standardized:+.1f} pp')
assert pooled == Fraction(27, 100)
assert standardized == Fraction(-3, 40)
assert pooled > 0 > standardized
