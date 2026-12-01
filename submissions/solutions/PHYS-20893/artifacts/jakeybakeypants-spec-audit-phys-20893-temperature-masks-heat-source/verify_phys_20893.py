from math import sqrt

HEAT_CAPACITY = 500.0
BASAL_HEAT = 12.0
FIXED_CONDUCTANCE = 1.0
SETPOINT = 37.0
GAIN = 3.0
INITIAL_T = 34.5
AMBIENTS = (23.0, 15.0, 23.0, 15.0)
STEPS_PER_BLOCK = 600
DT = 1.0


def simulate(mode):
    t = INITIAL_T
    trace = []
    conductances = []
    for ta in AMBIENTS:
        for _ in range(STEPS_PER_BLOCK):
            extra_heat = GAIN * (SETPOINT - t)
            heat = BASAL_HEAT
            conductance = FIXED_CONDUCTANCE
            if mode == 'thermogenesis':
                heat += extra_heat
            elif mode == 'variable-insulation':
                assert t > ta
                conductance -= extra_heat / (t - ta)
            assert heat > 0.0 and conductance > 0.0
            t += DT * (heat - conductance * (t - ta)) / HEAT_CAPACITY
            trace.append(t)
            conductances.append(conductance)
    return trace, conductances


def rmse(candidate, reference):
    return sqrt(sum((a - b) ** 2 for a, b in zip(candidate, reference, strict=True)) / len(reference))


reference, _ = simulate('thermogenesis')
alternative, conductances = simulate('variable-insulation')
baseline, _ = simulate('constant-heat-constant-conductance')
error = rmse(alternative, reference)
baseline_error = rmse(baseline, reference)
max_gap = max(abs(a - b) for a, b in zip(alternative, reference, strict=True))
cold_ta = 15.0
cold_equilibrium = (BASAL_HEAT + GAIN * SETPOINT + FIXED_CONDUCTANCE * cold_ta) / (GAIN + FIXED_CONDUCTANCE)
heat_a = BASAL_HEAT + GAIN * (SETPOINT - cold_equilibrium)
heat_b = BASAL_HEAT
assert baseline_error > 1.0 and max_gap < 1e-10
assert min(conductances) > 0.0 and heat_a - heat_b == 7.5
print('Synthetic temperature benchmark; no catalog adapter is invoked.')
print(f'Temperature samples: {len(reference)}')
print(f'Baseline RMSE: {baseline_error:.6f} K')
print(f'Variable-insulation RMSE: {error:.3e} K; maximum trace gap: {max_gap:.3e} K')
print(f'Variable conductance range: {min(conductances):.6f} to {max(conductances):.6f} W/K')
print(f'At the same cold equilibrium ({cold_equilibrium:.2f} C), heat production is {heat_a:.2f} W versus {heat_b:.2f} W.')
