from fractions import Fraction as F


def world(treated_untreated_losses, control_treated_losses):
    # Each row is one hectare: enrollment, forest loss without REDD+, forest loss with REDD+.
    enrolled = [(1, int(i < treated_untreated_losses), int(i < 10)) for i in range(100)]
    control = [(0, int(i < 30), int(i < control_treated_losses)) for i in range(100)]
    return enrolled + control


def observed(rows):
    return [(a, y1 if a else y0) for a, y0, y1 in rows]


def avoided_loss(rows):
    changes = [y0 - y1 for a, y0, y1 in rows if a]
    return F(sum(changes), len(changes))


def brier(rows, probabilities):
    return sum((probabilities[a] - y) ** 2 for a, y in rows) / len(rows)


causal = world(30, 10)
selection_only = world(10, 30)
rows = observed(causal)
assert rows == observed(selection_only)
assert all(y0 >= y1 for w in (causal, selection_only) for _, y0, y1 in w)

# Prespecified toy benchmark rules, not an implementation of the pending adapter.
baseline = brier(rows, {0: F(1, 5), 1: F(1, 5)})
candidate = brier(rows, {0: F(3, 10), 1: F(1, 10)})
gap = F(sum(y for a, y in rows if not a), 100) - F(sum(y for a, y in rows if a), 100)
effect_a = avoided_loss(causal)
effect_b = avoided_loss(selection_only)
lower_bound = abs(effect_a - effect_b) / 2
assert (baseline, candidate) == (F(16, 100), F(15, 100))
assert gap == effect_a == F(1, 5)
assert effect_b == 0 and lower_bound == F(1, 10)

print(f'Identical observed rows in both worlds: {len(rows)} hectares')
print(f'Toy Brier score: baseline {float(baseline):.3f}, candidate {float(candidate):.3f} (lower is better)')
print(f'Observed control-minus-enrolled loss gap: {float(100 * gap):.1f} percentage points')
print(f'True avoided loss among enrolled hectares: {float(100 * effect_a):.1f} pp in world A, {float(100 * effect_b):.1f} pp in world B')
print(f'Treating the observed gap as additionality is wrong by {float(100 * abs(gap - effect_b)):.1f} pp in world B')
print(f'Any point estimate from these observations has at least {float(100 * lower_bound):.1f} pp worst-case absolute error')
