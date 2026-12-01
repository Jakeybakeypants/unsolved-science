import math
import random

# Pure-stdlib reproduction (no numpy needed).
# Part A: the HR vs NHEJ split is not identifiable from aberration yields.
# Part B: a 'fixed-seed benchmark beating the public baseline' can be gamed by memorisation.


def poisson(rng, lam):
    L = math.exp(-lam)
    k = 0
    p = 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


# ---------------- Part A: identifiability ----------------
ALPHA0 = 40.0  # DSB induced per cell per Gy (toy)


def yield_model(dose, fN, mN, fH, mH):
    # Exchange aberration yield depends only on the effective misrepair
    # probability per DSB: fN*mN + fH*mH. Quadratic term = pairwise interaction.
    eff = fN * mN + fH * mH
    n_dsb = ALPHA0 * dose
    return 0.5 * eff * n_dsb + 0.5 * (eff * n_dsb) ** 2 / 40.0


A = dict(fN=0.8, mN=0.10, fH=0.2, mH=0.01)    # NHEJ-dominated misrepair
fN, mN = 0.2, 0.05
fH = 0.8
eff_A = A['fN'] * A['mN'] + A['fH'] * A['mH']
mH_B = (eff_A - fN * mN) / fH
B = dict(fN=fN, mN=mN, fH=fH, mH=mH_B)        # HR-dominated misrepair

max_diff = 0.0
for d in [0.0, 0.5, 1, 2, 3, 4, 6, 8]:
    ya = yield_model(d, **A)
    yb = yield_model(d, **B)
    max_diff = max(max_diff, abs(ya - yb))

shareA_N = A['fN'] * A['mN'] / eff_A
shareB_N = B['fN'] * B['mN'] / eff_A
print('PART A: identifiability of HR vs NHEJ roles')
print(f'  max |yield_A - yield_B| over doses = {max_diff:.3e}')
print(f'  Param set A: NHEJ share of misrepair = {shareA_N:.3f}')
print(f'  Param set B: NHEJ share of misrepair = {shareB_N:.3f}')
assert max_diff < 1e-12
assert shareA_N > 0.9 and shareB_N < 0.2
print('  => identical aberration data, opposite HR/NHEJ conclusions.')

# ---------------- Part B: fixed-seed overfitting ----------------
DOSES = [0.0, 0.5, 1.0, 2.0, 3.0, 4.0]
CELLS = 500


def true_mean(d):
    return 0.001 + 0.03 * d + 0.06 * d * d


def make_data(seed):
    rng = random.Random(seed)
    return [(d, poisson(rng, true_mean(d))) for d in DOSES for _ in range(CELLS)]


def mse(pred, data):
    return sum((p - y) ** 2 for p, (_, y) in zip(pred, data)) / len(data)


FIXED_SEED = 12345
fixed = make_data(FIXED_SEED)

# 'Public baseline' = the true generating dose-response (best achievable model).
baseline_pred = lambda data: [true_mean(d) for d, _ in data]
# 'Submission' = memorised per-cell counts from the fixed seed.
memorised = [y for _, y in fixed]

b_fixed = mse(baseline_pred(fixed), fixed)
s_fixed = mse(memorised, fixed)
print()
print('PART B: fixed-seed benchmark gaming')
print(f'  Fixed seed {FIXED_SEED}: baseline MSE = {b_fixed:.4f}, memoriser MSE = {s_fixed:.4f}')
assert s_fixed < b_fixed
print('  => memoriser objectively beats the baseline on the fixed-seed benchmark.')

wins = 0
b_tot = 0.0
s_tot = 0.0
N = 60
for s in range(1, N + 1):
    fresh = make_data(FIXED_SEED + 1000 + s)
    b = mse(baseline_pred(fresh), fresh)
    m = mse(memorised, fresh)
    b_tot += b
    s_tot += m
    if m < b:
        wins += 1
print(f'  Fresh seeds (n={N}): baseline mean MSE = {b_tot / N:.4f}, memoriser mean MSE = {s_tot / N:.4f}')
print(f'  Memoriser wins on {wins}/{N} fresh seeds')
assert wins == 0
assert s_tot / N > 1.5 * (b_tot / N)
print('  => fixed-seed win is pure overfitting; it carries no radiobiological content.')
print('PROOF COMPLETE: undefined baseline/metric, unidentifiable HR/NHEJ split, memorisable fixed seed.')
