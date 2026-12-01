from math import exp, sqrt

# Steady inputs for each trial: heat capacity in J/K, conductance in W/K.
C = 350.0
K = 0.1
INITIAL = 41.0
LATENT_HEAT = 2400.0  # J per gram of evaporated water
TRIALS = [(air, t) for air in (33.0, 34.0, 35.0)
          for t in (600.0, 1200.0, 1800.0, 3600.0)]
REFERENCE = (1.10, 0.45)
BASELINE = (1.10, 0.35)
SHIFTED = (1.60, 0.95)


def temperatures(model):
    metabolic_heat, evaporative_heat = model
    result = []
    for air, t in TRIALS:
        equilibrium = air + (metabolic_heat - evaporative_heat) / K
        result.append(equilibrium + (INITIAL - equilibrium) * exp(-K * t / C))
    return result


def rmse(predicted, reference):
    return sqrt(sum((a - b) ** 2 for a, b in zip(predicted, reference)) / len(reference))


def water_rate(model):
    return 3600.0 * model[1] / LATENT_HEAT


observed = temperatures(REFERENCE)
shifted = temperatures(SHIFTED)
baseline_rmse = rmse(temperatures(BASELINE), observed)
shifted_rmse = rmse(shifted, observed)
base_water_error = abs(water_rate(BASELINE) - water_rate(REFERENCE))
shift_water_error = abs(water_rate(SHIFTED) - water_rate(REFERENCE))
print('Synthetic benchmark illustrating the published criterion, not a run of the pending adapter')
print(f'Temperature RMSE: baseline {baseline_rmse:.6f} K, shifted {shifted_rmse:.6f} K')
print(f'Water loss: reference {water_rate(REFERENCE):.3f}, baseline {water_rate(BASELINE):.3f}, shifted {water_rate(SHIFTED):.3f} g/h')
print(f'Absolute water-loss error rises from {base_water_error:.3f} to {shift_water_error:.3f} g/h ({shift_water_error / base_water_error:.1f} times worse)')
assert baseline_rmse > 0.4 and shifted_rmse < 1e-12
assert abs(shift_water_error / base_water_error - 5.0) < 1e-12
