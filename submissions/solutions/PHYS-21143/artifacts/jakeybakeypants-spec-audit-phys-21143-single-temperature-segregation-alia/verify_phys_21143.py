from math import exp, isclose

K_B = 8.617333262145e-5  # eV/K
T_REF = 1000.0
T_TEST = 600.0

# Model parameters: segregation enthalpy in eV, entropy in units of k_B.
model_a = (-0.25, 0.0)
model_b = (0.05, (0.05 - model_a[0]) / (K_B * T_REF))


def odds(model, temperature, bulk_fraction):
    enthalpy, entropy_over_k = model
    return bulk_fraction / (1.0 - bulk_fraction) * exp(entropy_over_k - enthalpy / (K_B * temperature))


def coverage(model, temperature, bulk_fraction):
    value = odds(model, temperature, bulk_fraction)
    return value / (1.0 + value)


# Even a dense, independently measured composition sweep cannot break the alias.
bulk_fractions = [10.0 ** (-6.0 + 4.0 * i / 1000.0) for i in range(1001)]
max_gap = max(abs(coverage(model_a, T_REF, x) - coverage(model_b, T_REF, x)) for x in bulk_fractions)
assert isclose(model_a[0] - K_B * T_REF * model_a[1], model_b[0] - K_B * T_REF * model_b[1], rel_tol=0.0, abs_tol=1e-14)
assert max_gap < 1e-13

x = 0.005
reference = coverage(model_a, T_REF, x)
a_test = coverage(model_a, T_TEST, x)
b_test = coverage(model_b, T_TEST, x)
ratio = odds(model_a, T_TEST, x) / odds(model_b, T_TEST, x)
assert b_test < reference < a_test
assert a_test - b_test > 0.30
assert ratio > 10.0

print(f'At {T_REF:.0f} K: max coverage difference over {len(bulk_fractions)} compositions = {max_gap:.3e}')
print(f'At bulk fraction {x:.3f}: reference coverage = {reference:.6f}')
print(f'At {T_TEST:.0f} K: model A = {a_test:.6f}, model B = {b_test:.6f}')
print(f'Cooling produces opposite trends; coverage gap = {a_test - b_test:.6f}, odds ratio A/B = {ratio:.3f}')
