from math import exp, expm1, isclose

# Synthetic two-state model: precursor P and target framework M.
# Both cases have the same endpoint free energies and attempt frequency.
# Only the transition-state free energy changes.
k_b = 8.617333262e-5  # eV/K
temperature = 350.0  # K
hold = 3600.0  # s
g_p, g_m = 0.0, -0.20  # eV
attempt_rate = 1e12  # per second
threshold = 0.50  # illustrative endpoint, not a catalog requirement
beta = 1.0 / (k_b * temperature)


def run(barrier):
    g_ts = g_p + barrier
    forward = attempt_rate * exp(-beta * (g_ts - g_p))
    reverse = attempt_rate * exp(-beta * (g_ts - g_m))
    expected_ratio = exp(-beta * (g_m - g_p))
    assert isclose(forward / reverse, expected_ratio, rel_tol=1e-12)
    equilibrium = expected_ratio / (1.0 + expected_ratio)
    # Exact solution for an initially all-precursor sample.
    fraction = -equilibrium * expm1(-(forward + reverse) * hold)
    return (g_m - g_p, equilibrium), fraction


fast_screen, fast_fraction = run(0.95)
slow_screen, slow_fraction = run(1.30)
assert fast_screen == slow_screen
assert fast_fraction > 0.99 and slow_fraction < 0.001
assert fast_fraction >= threshold > slow_fraction
print(f'Identical screening outputs: delta G = {fast_screen[0]:.2f} eV; equilibrium target fraction = {fast_screen[1]:.8f}')
print(f'One-hour target fractions at {temperature:.0f} K: {fast_fraction:.8f} versus {slow_fraction:.8f}')
print(f'At an illustrative {threshold:.0%} target-fraction cutoff, the two cases have opposite outcomes.')
print('Both cases satisfy detailed balance. The endpoint equilibrium screen cannot identify the finite-time outcome.')