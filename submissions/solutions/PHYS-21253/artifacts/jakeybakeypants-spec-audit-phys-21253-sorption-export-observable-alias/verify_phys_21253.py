from math import exp, expm1, sqrt
from statistics import mean

DECAY_RATE = 0.01
TIMES = tuple(range(1, 31))


def activities(day, transfer_rate, sediment_fraction):
    survival = exp(-DECAY_RATE * day)
    water = survival * exp(-transfer_rate * day)
    transferred = survival * -expm1(-transfer_rate * day)
    sediment = sediment_fraction * transferred
    exported = (1.0 - sediment_fraction) * transferred
    return water, sediment, exported


def rmse(predicted, observed):
    return sqrt(mean((p - o) ** 2 for p, o in zip(predicted, observed)))


reference = [activities(day, 0.09, 0.90) for day in TIMES]
swapped = [activities(day, 0.09, 0.10) for day in TIMES]
baseline = [activities(day, 0.07, 0.90) for day in TIMES]

for series in (reference, swapped, baseline):
    for day, state in zip(TIMES, series):
        assert min(state) >= 0.0
        assert abs(sum(state) - exp(-DECAY_RATE * day)) < 1e-12

reference_water = [state[0] for state in reference]
baseline_error = rmse([state[0] for state in baseline], reference_water)
swapped_error = rmse([state[0] for state in swapped], reference_water)
reference_sediment = reference[-1][1]
swapped_sediment = swapped[-1][1]
sediment_ratio = reference_sediment / swapped_sediment

assert baseline_error > 0.05
assert swapped_error == 0.0
assert abs(sediment_ratio - 9.0) < 1e-12

print('Synthetic dissolved-activity benchmark. Activity is normalized to its initial value.')
print(f'Baseline dissolved RMSE over 30 samples = {baseline_error:.6f}')
print(f'Swapped-pathway dissolved RMSE over 30 samples = {swapped_error:.6f}')
print(f'Day-30 sediment activity is {reference_sediment:.6f} in the reference and {swapped_sediment:.6f} in the swapped model.')
print(f'The baseline-beating model underpredicts sediment activity by a factor of {sediment_ratio:.1f}.')
print('Both models satisfy decay-adjusted activity balance when exported material is included.')
