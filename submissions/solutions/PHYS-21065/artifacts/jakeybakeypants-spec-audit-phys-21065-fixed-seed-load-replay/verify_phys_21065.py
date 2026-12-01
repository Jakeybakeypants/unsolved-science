from random import Random
from statistics import fmean

K1 = 100_000_000.0
K2 = 80_000_000.0
GAP = 8e-6


def reaction(x):
    return K1 * x + K2 * max(0.0, x - GAP)


def reference(load):
    low, high = 0.0, load / K1
    for _ in range(60):
        mid = (low + high) / 2.0
        if reaction(mid) < load:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def baseline(load):
    return load / (K1 + K2)


def fixture(seed):
    rng = Random(seed)
    return [rng.uniform(200.0, 2000.0) for _ in range(64)]


def score(predict, loads):
    pairs = [(load, predict(load)) for load in loads]
    mae_um = 1e6 * fmean(abs(x - reference(load)) for load, x in pairs)
    residual_n = max(abs(reaction(x) - load) for load, x in pairs)
    return mae_um, residual_n


public = fixture(21065)
held_out = fixture(41065)
assert not set(public).intersection(held_out)
# Offline fixture materialization. The submitted predictor needs only this table.
answers = {load: reference(load) for load in public}


def replay(load):
    return answers.get(load, 0.0)


print('Specification witness: illustrative contact fixture, not a deployed adapter test')
results = {}
for name, loads in [('public', public), ('held-out', held_out)]:
    b_mae, b_res = score(baseline, loads)
    r_mae, r_res = score(replay, loads)
    results[name] = b_mae, r_mae, r_res
    hits = sum(load in answers for load in loads)
    print(f'{name}: replay hits {hits}/{len(loads)}')
    print(f'  baseline: MAE {b_mae:.6f} um; max force residual {b_res:.3f} N')
    print(f'  replay:   MAE {r_mae:.6f} um; max force residual {r_res:.3f} N')

b_public, r_public, _ = results['public']
b_hidden, r_hidden, force_hidden = results['held-out']
assert r_public == 0.0 < b_public
assert r_hidden > b_hidden
assert force_hidden == max(held_out)
print('Replay beats the baseline by 100% on public MAE, but violates equilibrium on every held-out load.')
