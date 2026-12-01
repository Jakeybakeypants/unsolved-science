from math import erfc, sqrt

# Each row gives the outcome without and with exposure, then the
# numbers of unexposed and exposed fans with those potential outcomes.
positive_effect = [(0, 0, 20, 20), (0, 1, 60, 60), (1, 1, 20, 20)]
negative_effect = [(0, 0, 80, 10), (1, 0, 10, 10), (1, 1, 10, 80)]


def measure(rows):
    unexposed = sum(n0 for y0, y1, n0, n1 in rows)
    exposed = sum(n1 for y0, y1, n0, n1 in rows)
    unexposed_buyers = sum(y0 * n0 for y0, y1, n0, n1 in rows)
    exposed_buyers = sum(y1 * n1 for y0, y1, n0, n1 in rows)
    effect = sum((y1 - y0) * (n0 + n1) for y0, y1, n0, n1 in rows)
    return (unexposed, unexposed_buyers, exposed, exposed_buyers), effect


positive_table, positive_total_effect = measure(positive_effect)
negative_table, negative_total_effect = measure(negative_effect)
assert positive_table == negative_table == (100, 20, 100, 80)
unexposed, unexposed_buyers, exposed, exposed_buyers = positive_table
population = unexposed + exposed
assert (positive_total_effect, negative_total_effect) == (120, -20)
observed_gap = exposed_buyers / exposed - unexposed_buyers / unexposed
print(f'Both worlds: exposed {exposed_buyers}/{exposed} buy, unexposed {unexposed_buyers}/{unexposed} buy')
print(f'Observed purchase-rate gap: {100 * observed_gap:+.1f} percentage points')
pooled = (unexposed_buyers + exposed_buyers) / population
for copies in (1, 10):
    se = sqrt(pooled * (1 - pooled) * (1 / (copies * exposed) + 1 / (copies * unexposed)))
    p_value = erfc(abs(observed_gap / se) / sqrt(2))
    assert p_value < 1e-16
    print(f'Pooled two-proportion z test at N={copies * population}, with counts scaled by {copies}: p={p_value:.3g} in both worlds')
print(f'True average exposure effect in world A: {100 * positive_total_effect / population:+.1f} percentage points')
print(f'True average exposure effect in world B: {100 * negative_total_effect / population:+.1f} percentage points')
