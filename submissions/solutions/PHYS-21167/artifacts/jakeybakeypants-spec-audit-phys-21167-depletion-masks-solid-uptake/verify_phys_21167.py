from math import expm1, fsum, isclose


def compartments(time, solid_share):
    # Normalized, decay-corrected tracer inventory. Initially all aqueous.
    # Both sinks release at rate 0.2; their combined uptake rate is 0.8.
    retained = -0.8 * expm1(-time)
    return 1.0 - retained, solid_share * retained, (1.0 - solid_share) * retained


times = [i / 10 for i in range(101)]
strong = [compartments(t, 0.9) for t in times]
weak = [compartments(t, 0.1) for t in times]
max_aqueous_gap = max(abs(a[0] - b[0]) for a, b in zip(strong, weak))
max_balance_error = max(abs(fsum(row) - 1.0) for row in strong + weak)
assert max_aqueous_gap == 0.0
assert max_balance_error < 1e-15
assert all(min(row) >= 0.0 for row in strong + weak)

# Exact equilibrium: aqueous fraction 0.2, combined retained fraction 0.8.
# Set liquid volume per unit solid mass to 1 for the coefficient comparison.
aqueous_eq = 0.2
retained_eq = 0.8
solid_strong = 0.9 * retained_eq
solid_weak = 0.1 * retained_eq
apparent_kd = retained_eq / aqueous_eq
strong_kd = solid_strong / aqueous_eq
weak_kd = solid_weak / aqueous_eq
assert isclose(strong_kd / weak_kd, 9.0)
assert isclose(apparent_kd / weak_kd, 10.0)

print(f'Aqueous observations compared: {len(times)}')
print(f'Maximum aqueous difference: {max_aqueous_gap:g}')
print(f'Maximum total inventory error: {max_balance_error:.3g}')
print(f'Equilibrium target-solid fractions: {solid_strong:.2f} vs {solid_weak:.2f}')
print(f'Depletion-inferred Kd for either model: {apparent_kd:.2f}')
print(f'True target-solid Kd: {strong_kd:.2f} vs {weak_kd:.2f}')
print(f'Depletion-only overestimate for the weak-uptake model: {apparent_kd / weak_kd:.1f}x')
