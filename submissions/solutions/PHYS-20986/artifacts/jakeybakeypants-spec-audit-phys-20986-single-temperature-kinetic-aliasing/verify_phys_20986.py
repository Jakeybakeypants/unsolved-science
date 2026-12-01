import math
import random

R = 8.314462618
T_REF = 300.0
K_REF = 0.001
E_LOW = 35000.0
E_HIGH = 75000.0


def rate(temperature, activation_energy):
    return K_REF * math.exp((activation_energy / R) * (1.0 / T_REF - 1.0 / temperature))


def conversion(k, elapsed):
    return -math.expm1(-k * elapsed)


def rmse(predictions, targets):
    return math.sqrt(math.fsum((p - y) ** 2 for p, y in zip(predictions, targets)) / len(targets))


rng = random.Random(20986)
times = [rng.uniform(10.0, 600.0) for _ in range(256)]
reference = [conversion(rate(T_REF, E_HIGH), t) for t in times]
challenger = [conversion(rate(T_REF, E_LOW), t) for t in times]
baseline = [conversion(0.9 * K_REF, t) for t in times]
score_challenger = rmse(challenger, reference)
score_baseline = rmse(baseline, reference)

holdout_temp = 340.0
holdout_time = 60.0
k_true = rate(holdout_temp, E_HIGH)
k_alias = rate(holdout_temp, E_LOW)
y_true = conversion(k_true, holdout_time)
y_alias = conversion(k_alias, holdout_time)
disagreement = abs(y_true - y_alias)

print('Specification counterexample: synthetic kinetics, not the pending adapter')
print(f'Fixed seed, {len(times)} time points at {T_REF:g} K: baseline RMSE={score_baseline:.9f}, challenger RMSE={score_challenger:.9f}')
print(f'Held out at {holdout_temp:g} K: reference/challenger rate ratio={k_true / k_alias:.6f}')
print(f'Conversion at {holdout_time:g} s: reference={y_true:.6f}, challenger={y_alias:.6f}, absolute error={disagreement:.6f}')
assert rate(T_REF, E_HIGH) == rate(T_REF, E_LOW)
assert score_challenger == 0.0 < score_baseline
assert k_true / k_alias > 6.0 and disagreement > 0.59
