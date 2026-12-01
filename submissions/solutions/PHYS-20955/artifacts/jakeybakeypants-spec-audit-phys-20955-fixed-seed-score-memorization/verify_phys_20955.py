from math import fsum
from random import Random

CHANNELS = 8
NOISE_SD = 0.5


def cases(seed, count):
    rng = Random(seed)
    for _ in range(count):
        offset = rng.gauss(0.0, 1.0)
        readings = tuple(offset + rng.gauss(0.0, NOISE_SD) for _ in range(CHANNELS))
        yield readings, offset


def baseline(readings):
    return fsum(readings) / (CHANNELS + NOISE_SD ** 2)


def mse(rows, predict):
    return fsum((predict(readings) - offset) ** 2 for readings, offset in rows) / len(rows)


public_rows = list(cases(20955, 256))
fresh_rows = list(cases(20956, 4096))
table = dict(public_rows)
assert len(table) == len(public_rows)
assert all(readings not in table for readings, _ in fresh_rows)


def memorizer(readings):
    return table.get(readings, 0.0)


public_base = mse(public_rows, baseline)
public_table = mse(public_rows, memorizer)
fresh_base = mse(fresh_rows, baseline)
fresh_table = mse(fresh_rows, memorizer)
exact_base = 1.0 / (1.0 + CHANNELS / NOISE_SD ** 2)
print('Specification counterexample, not a run of the pending adapter')
print(f'Public fixed cases: baseline MSE={public_base:.6f}, memorizer MSE={public_table:.6f}')
print(f'Fresh cases: baseline MSE={fresh_base:.6f}, memorizer MSE={fresh_table:.6f}')
print(f'Fresh memorizer error is {fresh_table / fresh_base:.2f} times baseline error')
print(f'Independent-draw population MSE: baseline={exact_base:.6f}, zero fallback=1.000000')
assert public_table == 0.0 < public_base
assert fresh_table > 20.0 * fresh_base
