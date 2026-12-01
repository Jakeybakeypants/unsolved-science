from fractions import Fraction
from math import erfc, sqrt

# Synthetic cohort: four neuroticism-by-trauma strata, 1000 people each.
# Within each stratum, cortisol groups have exactly the same PTSD risk.
rows = []
for n, t, high_count, risk_percent in [(0, 0, 100, 15), (0, 1, 300, 35), (1, 0, 700, 55), (1, 1, 900, 75)]:
    for c, total in [(0, 1000 - high_count), (1, high_count)]:
        cases, remainder = divmod(total * risk_percent, 100)
        assert remainder == 0
        rows.append((c, n, t, total, cases))

def counts(index, level, data):
    return tuple(sum(row[j] for row in data if row[index] == level) for j in (4, 3))

def compare(index, data):
    a, na = counts(index, 1, data)
    b, nb = counts(index, 0, data)
    rd = Fraction(a, na) - Fraction(b, nb)
    pooled = (a + b) / (na + nb)
    z = float(rd) / sqrt(pooled * (1 - pooled) * (1 / na + 1 / nb))
    return rd, erfc(abs(z) / sqrt(2))

for i, label, expected in [(0, 'cortisol', Fraction(28, 100)), (1, 'neuroticism', Fraction(40, 100)), (2, 'trauma', Fraction(20, 100))]:
    rd, p = compare(i, rows)
    print(f'Pooled {label}: PTSD risk difference = {float(rd):+.2%}, Pearson p = {p:.3g}')
    assert rd == expected and p < 0.05 / 3

adjusted = Fraction(0)
for n in (0, 1):
    for t in (0, 1):
        stratum = [row for row in rows if row[1:3] == (n, t)]
        rd, _ = compare(0, stratum)
        adjusted += rd / 4
        print(f'Neuroticism={n}, trauma={t}: cortisol PTSD risk difference = {float(rd):+.2%}')
        assert rd == 0
assert adjusted == 0
print(f'Standardized cortisol risk difference = {float(adjusted):+.2%}')
print('Same cohort: all three pooled tests reject after Bonferroni correction, but the within-stratum cortisol contrast is exactly zero in every stratum.')
