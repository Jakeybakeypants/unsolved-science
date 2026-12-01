from math import exp, isclose


def trajectories(t, zwitterionic_fraction):
    # S enters either a zwitterionic intermediate or a noncovalent complex.
    # Both hidden states have the same total exit rate and product branching.
    # The complex forms the beta-lactam without a zwitterionic intermediate.
    substrate = exp(-2.0 * t)
    intermediate_pool = 2.0 * (exp(-t) - substrate)
    product = (1.0 - exp(-t)) ** 2
    zwitterion = zwitterionic_fraction * intermediate_pool
    complex_population = (1.0 - zwitterionic_fraction) * intermediate_pool
    cis = 0.75 * product
    trans = 0.25 * product
    assert isclose(substrate + zwitterion + complex_population + cis + trans, 1.0, abs_tol=1e-14)
    return (substrate, cis, trans), zwitterion, zwitterionic_fraction * product


mostly_zwitterionic = 0.99
mostly_direct = 0.01
max_error = 0.0
for i in range(201):
    t = i / 20.0
    first, _, _ = trajectories(t, mostly_zwitterionic)
    second, _, _ = trajectories(t, mostly_direct)
    max_error = max(max_error, *(abs(a - b) for a, b in zip(first, second)))
assert max_error == 0.0

# At this time half the initial population occupies the hidden states.
t_star = 0.6931471805599453
observed, zwitterion_a, via_zwitterion_a = trajectories(t_star, mostly_zwitterionic)
_, zwitterion_b, via_zwitterion_b = trajectories(t_star, mostly_direct)
product = observed[1] + observed[2]
flux_gap = abs(via_zwitterion_a - via_zwitterion_b) / product
assert isclose(flux_gap, 0.98, abs_tol=1e-14)
assert isclose(abs(zwitterion_a - zwitterion_b), 0.49, abs_tol=1e-14)
print(f'Maximum difference in substrate, cis and trans traces across 201 times: {max_error:.1e}')
print(f'Product formed through the zwitterion: {via_zwitterion_a / product:.0%} versus {via_zwitterion_b / product:.0%}')
print(f'Zwitterion population at t = ln(2), relative to initial substrate: {zwitterion_a:.3f} versus {zwitterion_b:.3f}')
