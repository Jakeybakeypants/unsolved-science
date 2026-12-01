from random import Random

# Synthetic mineral-polymorph benchmark, not the pending catalog verifier.
# Integer grid: T in kelvin, P in MPa. Phase B is stable when delta G < 0.
# Delta G in J/mol is 10000 - 10*T - P, with delta V = -1 cm^3/mol.
T_MIN, T_MAX, P_COUNT = 600, 1199, 4000
N = (T_MAX - T_MIN + 1) * P_COUNT


def phase_b(case, enthalpy_bias=0):
    t_offset, p = divmod(case, P_COUNT)
    return int(10000 + enthalpy_bias - 10 * (T_MIN + t_offset) - p < 0)


def count_b(enthalpy_bias=0):
    # At each temperature, count integer pressures strictly above the boundary.
    return sum(max(0, min(P_COUNT, P_COUNT - 1 - (10000 + enthalpy_bias - 10 * t)))
               for t in range(T_MIN, T_MAX + 1))


public_cases = Random(21020).sample(range(N), 1024)
# Freeze outputs on the known suite. The candidate never computes a phase boundary.
lookup = {case: phase_b(case) for case in public_cases}
lookup_public_hits = sum(lookup.get(case, 0) == phase_b(case) for case in public_cases)
baseline_public_hits = sum(phase_b(case, 500) == phase_b(case) for case in public_cases)
true_b = count_b()
# The positively biased baseline predicts B only where B really is stable.
baseline_grid_hits = N - true_b + count_b(500)
# Lookup predicts A everywhere else: all true A cases plus memorized B cases pass.
lookup_grid_hits = N - true_b + sum(lookup.values())
m = len(public_cases)
assert lookup_public_hits == m > baseline_public_hits
assert lookup_grid_hits < baseline_grid_hits
print('Synthetic deterministic benchmark; no live-verifier bypass is claimed.')
print(f'Fixed public suite: lookup {lookup_public_hits}/{m}; baseline {baseline_public_hits}/{m}')
print(f'Exact full-grid accuracy over {N:,} states: lookup {lookup_grid_hits / N:.4%}; baseline {baseline_grid_hits / N:.4%}')
print(f'Exact unseen-grid accuracy: lookup {(lookup_grid_hits - lookup_public_hits) / (N - m):.4%}; baseline {(baseline_grid_hits - baseline_public_hits) / (N - m):.4%}')
