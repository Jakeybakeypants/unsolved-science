import math
import random

N = 5
EC50 = [1.0, 2.0, 0.5, 4.0, 1.5]


def gen(seed, n=300):
    r = random.Random(seed)
    rows = []
    for _ in range(n):
        doses = tuple(round(r.lognormvariate(0, 1), 6) for _ in range(N))
        tu = sum(d / e for d, e in zip(doses, EC50))
        y = tu / (1 + tu) + r.gauss(0, 0.02)
        rows.append((doses, y))
    return rows


def independent_action(doses):
    p = 1.0
    for d, e in zip(doses, EC50):
        x = d / e
        p *= 1 / (1 + x)
    return 1 - p


def max_single(doses):
    return max((d / e) / (1 + d / e) for d, e in zip(doses, EC50))


def mae(model, rows):
    return sum(abs(model(d) - y) for d, y in rows) / len(rows)


FIXED_SEED = 1234
fixed = gen(FIXED_SEED)
table = {d: y for d, y in fixed}


def memorizer(doses):
    return table.get(doses, 0.5)


print('Ground truth: dose addition (TU/(1+TU)) + noise; 5 EDC mixture')
print('PHYS-20368 criteria name no baseline, metric, dataset or seed.')
print()
print('Baseline choice changes what beating the baseline means (fixed seed):')
bA = mae(independent_action, fixed)
bB = mae(max_single, fixed)
print('  MAE independent-action baseline : %.4f' % bA)
print('  MAE max-single-compound baseline: %.4f' % bB)
print('  A model with MAE 0.15 beats B: %s, beats A: %s' % (0.15 < bB, 0.15 < bA))
print()
mf = mae(memorizer, fixed)
print('Fixed-seed overfit (lookup table of seed %d outputs):' % FIXED_SEED)
print('  memorizer MAE on fixed seed: %.4f (baselines %.4f / %.4f)' % (mf, bA, bB))
fresh = [mae(memorizer, gen(s)) for s in range(1, 21)]
fresh_A = [mae(independent_action, gen(s)) for s in range(1, 21)]
print('  memorizer mean MAE on 20 fresh seeds: %.4f' % (sum(fresh) / 20))
print('  independent-action mean MAE fresh   : %.4f' % (sum(fresh_A) / 20))
assert mf < 0.001 and mf < bA and mf < bB
assert sum(fresh) / 20 > sum(fresh_A) / 20
print()
print('PROOF: memorizer scores a near-perfect MAE on the fixed seed, beating every baseline,')
print('but has no scientific content and is worse than the baseline on fresh data.')
print('Baseline and metric are also unidentified, so beating the baseline is ambiguous.')
