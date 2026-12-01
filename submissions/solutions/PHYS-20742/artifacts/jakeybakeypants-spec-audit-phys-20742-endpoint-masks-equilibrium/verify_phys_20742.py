from math import expm1, log1p, sqrt
from random import Random

# Closed, well-mixed batch: V = 1 L, m = 1 g, q(0) = 0.
# dq/dt = ka*C - kd*q; V*C + m*q = V*C0.
# Both rate constants are positive, and Kd = ka/kd in L/g.
V, M, T = 1.0, 1.0, 60.0

def rates(eq_removal, endpoint_removal):
    relaxation = -log1p(-endpoint_removal / eq_removal) / T
    return relaxation * eq_removal * V / M, relaxation * (1.0 - eq_removal)

def dissolved(model, c0, t):
    ka, kd = model
    relaxation = kd + M * ka / V
    eq_removal = (M * ka / V) / relaxation
    return c0 * (1.0 + eq_removal * expm1(-relaxation * t))

def removal(model, c0, t):
    return 1.0 - dissolved(model, c0, t) / c0

reference = rates(0.90, 0.40)
baseline = rates(0.90, 0.39)
candidate = rates(0.50, 0.40)
rng = Random(20742)
loads = [rng.uniform(0.01, 0.10) for _ in range(32)]

def rmse(model, t):
    errors = [removal(model, c0, t) - removal(reference, c0, t) for c0 in loads]
    return sqrt(sum(e * e for e in errors) / len(errors))

candidate_endpoint = rmse(candidate, T)
baseline_endpoint = rmse(baseline, T)
candidate_equilibrium = rmse(candidate, float('inf'))
baseline_equilibrium = rmse(baseline, float('inf'))
candidate_late = rmse(candidate, 300.0)
baseline_late = rmse(baseline, 300.0)
kd_ref = reference[0] / reference[1]
kd_candidate = candidate[0] / candidate[1]
assert candidate_endpoint < 1e-12 and abs(baseline_endpoint - 0.01) < 1e-12
assert abs(candidate_equilibrium - 0.40) < 1e-12 and baseline_equilibrium < 1e-12
assert candidate_late > 0.35 and baseline_late < 0.01
assert abs(kd_ref / kd_candidate - 9.0) < 1e-12
print('Synthetic reference and illustrative endpoint verifier; not a deployed adapter test.')
print(f'60 min removal RMSE over {len(loads)} loads: candidate={candidate_endpoint:.3g}, baseline={baseline_endpoint:.3g}')
print(f'300 min removal RMSE: candidate={candidate_late:.6f}, baseline={baseline_late:.6f}')
print(f'Equilibrium removal RMSE: candidate={candidate_equilibrium:.3g}, baseline={baseline_equilibrium:.3g}')
print(f'Equilibrium Kd in L/g: reference={kd_ref:.3g}, candidate={kd_candidate:.3g}, ratio={kd_ref / kd_candidate:.3g}')
