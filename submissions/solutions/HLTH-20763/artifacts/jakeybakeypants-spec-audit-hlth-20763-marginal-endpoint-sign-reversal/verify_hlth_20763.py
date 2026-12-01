from fractions import Fraction as F

# Exact synthetic arm distributions. Cells: both outcomes, control only,
# no serious toxicity only, neither. These are not clinical data.
comparator = (75, 5, 5, 15)
particle_a = (72, 13, 13, 2)
particle_b = (81, 4, 4, 11)


def outcomes(cells):
    both, control_only, no_toxicity_only, neither = cells
    n = sum(cells)
    return F(both + control_only, n), F(both + no_toxicity_only, n), F(both, n)


def brier(marginal_rates, predictions):
    return sum(r * (1 - p)**2 + (1 - r) * p**2
               for r, p in zip(marginal_rates, predictions)) / len(predictions)


c = outcomes(comparator)
a = outcomes(particle_a)
b = outcomes(particle_b)
assert a[:2] == b[:2] == (F(85, 100), F(85, 100))

# Illustrative deterministic score: mean Brier loss across both arms
# and both outcomes, scored separately. Lower is better.
rates = c[:2] + a[:2]
assert rates == c[:2] + b[:2]
baseline = brier(rates, (F(80, 100),) * 4)
candidate = brier(rates, (F(80, 100), F(80, 100), F(85, 100), F(85, 100)))
assert baseline - candidate == F(1, 800)

delta_a = a[2] - c[2]
delta_b = b[2] - c[2]
lo = max(F(0), a[0] + a[1] - 1) - c[2]
hi = min(a[:2]) - c[2]
assert (delta_a, delta_b) == (F(-3, 100), F(6, 100))
assert (lo, hi) == (F(-5, 100), F(10, 100))

print(f'Illustrative marginal Brier loss in both worlds: baseline={float(baseline):.5f}, candidate={float(candidate):.5f}')
print(f'Tumor control without serious toxicity: comparator={float(c[2]):.0%}, particle A={float(a[2]):.0%}, particle B={float(b[2]):.0%}')
print(f'Particle minus comparator: A={float(100 * delta_a):+.0f} pp, B={float(100 * delta_b):+.0f} pp')
print(f'Sharp effect bounds with these particle marginals and the comparator joint rate fixed: [{float(100 * lo):+.0f}, {float(100 * hi):+.0f}] pp')
