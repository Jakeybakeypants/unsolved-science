from math import cos, sqrt, tau
from random import Random
from statistics import fmean

TRUE_HZ = 2.0
ALIAS_HZ = 12.0
BASELINE_HZ = 2.1
MASS_KG = 1.0
rng = Random(21034)
amplitudes = [rng.uniform(0.5, 1.5) for _ in range(8)]


def displacement(frequency, time, amplitude):
    return amplitude * cos(tau * frequency * time)


def rmse(frequency, sample_rate, duration=2):
    return sqrt(fmean(
        (displacement(frequency, n / sample_rate, amplitude)
         - displacement(TRUE_HZ, n / sample_rate, amplitude)) ** 2
        for amplitude in amplitudes
        for n in range(duration * sample_rate + 1)
    ))


sampled_alias = rmse(ALIAS_HZ, 10)
sampled_baseline = rmse(BASELINE_HZ, 10)
dense_alias = rmse(ALIAS_HZ, 1000)
dense_baseline = rmse(BASELINE_HZ, 1000)
true_quarter = displacement(TRUE_HZ, 0.25, 1.0)
alias_quarter = displacement(ALIAS_HZ, 0.25, 1.0)
stiffness_ratio = (MASS_KG * (tau * ALIAS_HZ) ** 2) / (MASS_KG * (tau * TRUE_HZ) ** 2)

assert sampled_alias < 1e-12 and sampled_baseline > 0.1
assert dense_alias > dense_baseline
assert abs(true_quarter - alias_quarter) > 1.99
assert abs(stiffness_ratio - 36) < 1e-12

print('Specification counterexample, not a test of a deployed adapter')
print(f'10 Hz displacement RMSE: wrong model {sampled_alias:.3e} m, baseline {sampled_baseline:.6f} m')
print(f'1000 Hz displacement RMSE: wrong model {dense_alias:.6f} m, baseline {dense_baseline:.6f} m')
print(f'At 0.25 s for a 1 m release: reference {true_quarter:+.1f} m, wrong model {alias_quarter:+.1f} m')
print(f'Inferred stiffness / reference stiffness: {stiffness_ratio:.1f}')
print('Exact alias: at t = n/10 s the phase difference is 2*pi*n for every integer n.')
