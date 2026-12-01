from math import sqrt
from random import Random

N0 = 1.0
F0 = 0.3


def friction(load, speed, exponent):
    speed_factor = 0.8 + 0.2 / (1.0 + speed / 0.01)
    return F0 * (load / N0) ** exponent * speed_factor


def nrmse(predicted, reference):
    return sqrt(sum((p - r) ** 2 for p, r in zip(predicted, reference)) / sum(r ** 2 for r in reference))


rng = Random(21154)
speeds = [10.0 ** rng.uniform(-4.0, -1.0) for _ in range(256)]
public_reference = [friction(N0, v, 2.0 / 3.0) for v in speeds]
public_baseline = [0.9 * f for f in public_reference]
public_candidate = [friction(N0, v, 1.0) for v in speeds]
base_error = nrmse(public_baseline, public_reference)
public_error = nrmse(public_candidate, public_reference)
print('Illustrative benchmark permitted by the written criterion; not a run of the pending adapter.')
print(f'Public test: {len(speeds)} sliding speeds, one normal load ({N0:g} N)')
print(f'Baseline normalized RMSE: {base_error:.1%}')
print(f'Coulomb candidate normalized RMSE: {public_error:.1%}')
print(f'Maximum public force difference between laws: {max(abs(p - r) for p, r in zip(public_candidate, public_reference)):.1e} N')
assert public_error == 0.0 and public_error < base_error

for load, expected in [(8.0, 1.0), (27.0, 2.0)]:
    reference = [friction(load, v, 2.0 / 3.0) for v in speeds]
    candidate = [friction(load, v, 1.0) for v in speeds]
    error = nrmse(candidate, reference)
    print(f'Change only the load to {load:g} N: candidate/reference = {candidate[0] / reference[0]:.1f}; normalized RMSE = {error:.1%}')
    assert abs(error - expected) < 1e-12

print('At the public load, the load exponent is unidentifiable for every speed and every seed.')
