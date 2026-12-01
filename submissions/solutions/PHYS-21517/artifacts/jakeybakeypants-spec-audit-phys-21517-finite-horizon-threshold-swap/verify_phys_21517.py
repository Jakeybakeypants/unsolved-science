from fractions import Fraction as F


def extremal_state(x, mu):
    assert mu > 0 and mu * mu == 1 + 2 * x
    charge = x * mu
    energy = x + F(3, 2) * x * x
    # For y = r squared, y squared times the metric function is
    # (y - x) squared times (y + 1 + 2*x). Check its coefficients.
    c = 1 + 2 * x
    assert c - 2 * x == 1
    assert x * x - 2 * x * c == -2 * energy
    assert x * x * c == charge * charge
    return energy, charge


def slope(x, mu):
    assert mu > 0 and mu * mu == 1 + 2 * x
    # E = x + 3*x squared/2, Q = x*sqrt(1 + 2*x).
    return (1 + 3 * x) / (mu + x / mu)


candidate_energy, candidate_charge = F(18), F(9)
ratio = candidate_energy / candidate_charge
initial_energy, initial_charge = extremal_state(F(4), F(3))
final_energy, final_charge = extremal_state(F(3, 2), F(2))
assert initial_charge - final_charge == candidate_charge
budget = initial_energy - final_energy - candidate_energy
assert budget == F(41, 8)
print(f'Finite-radius energy budget: {initial_energy} - {final_energy} - {candidate_energy} = {budget} > 0 at exactly conserved charge')

for label, x, mu, expected in (
    ('Finite horizon', F(4), F(3), F(1)),
    ('Smaller horizon', F(5, 8), F(3, 2), F(-1, 2)),
    ('Small-hole limit', F(0), F(1), F(-1)),
):
    gap = slope(x, mu) - ratio
    assert gap == expected
    print(f'{label}: x={x}, extremal slope minus candidate energy/charge = {gap}')

crossing = (ratio * ratio - 1) / 2
assert slope(crossing, ratio) == ratio
print(f'Exact sign change at x={crossing}; the positive finite-radius budget does not certify the small-hole bound')
