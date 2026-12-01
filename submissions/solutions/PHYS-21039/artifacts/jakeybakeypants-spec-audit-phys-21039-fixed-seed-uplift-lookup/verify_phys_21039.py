from math import isclose, sqrt
from random import Random
from statistics import mean


def cases(seed):
    rng = Random(seed)
    return [
        (rng.uniform(2.0, 5.0), rng.uniform(0.5, 1.5), rng.uniform(0.0, 4.0))
        for _ in range(128)
    ]


def reference(case):
    depth, amplitude, radius = case
    return amplitude * depth / (radius**2 + depth**2)**1.5


def baseline(case):
    return 0.9 * reference(case)


def rmse(predict, samples):
    return sqrt(mean((predict(case) - reference(case))**2 for case in samples))


public_cases = cases(21039)
fresh_cases = cases(21040)
assert set(public_cases).isdisjoint(fresh_cases)

# Generate the public prediction table offline.
table = {case: reference(case) for case in public_cases}


def lookup(case):
    return table.get(case, 0.0)


public_baseline = rmse(baseline, public_cases)
public_lookup = rmse(lookup, public_cases)
fresh_baseline = rmse(baseline, fresh_cases)
fresh_lookup = rmse(lookup, fresh_cases)
ratio = fresh_lookup / fresh_baseline

assert public_lookup == 0.0 < public_baseline
assert isclose(ratio, 10.0, rel_tol=1e-12)
print(f'Public fixed seed, 128 cases: lookup RMSE={public_lookup:.8f}, baseline RMSE={public_baseline:.8f}')
print(f'Fresh seed, 128 cases: lookup RMSE={fresh_lookup:.8f}, baseline RMSE={fresh_baseline:.8f}')
print(f'Fresh-seed lookup has {ratio:.1f} times the baseline RMSE')
