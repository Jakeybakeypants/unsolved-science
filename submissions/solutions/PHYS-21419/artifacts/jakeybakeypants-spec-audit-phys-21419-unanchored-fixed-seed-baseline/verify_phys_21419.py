import math
import random

# Toy stand-in for the 'vibrational study of mobile proton' benchmark.
# PHYS-21419 criteria: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.' No observable, dataset, metric,
# baseline, or held-out protocol is specified, and verifier_repo is 'pending'.
# This script shows that such a criterion is gameable and ill-defined.

FIXED_SEED = 1234


def gen(seed, n=40):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        r = rng.uniform(2.45, 2.95)  # O...O distance (Angstrom), hypothetical
        x = (2.95 - r) / 0.5
        nu = 3650.0 - 1800.0 * x - 600.0 * x * x + rng.gauss(0.0, 15.0)  # cm^-1
        out.append((r, nu))
    return out


def ols(data):
    n = len(data)
    mx = sum(d[0] for d in data) / n
    my = sum(d[1] for d in data) / n
    sxx = sum((d[0] - mx) ** 2 for d in data)
    sxy = sum((d[0] - mx) * (d[1] - my) for d in data)
    b = sxy / sxx
    return my - b * mx, b, my


def rmse(pred, data):
    return math.sqrt(sum((pred(r) - y) ** 2 for r, y in data) / len(data))


train = gen(1)
a, b, ymean = ols(train)


def baseline_linear(r):
    return a + b * r


def baseline_constant(r):
    return ymean


# Exploit 1: seed-memorising 'solution' (lookup table of the fixed-seed targets)
fixed_test = gen(FIXED_SEED)
table = {r: y for r, y in fixed_test}


def cheat(r):
    return table.get(r, ymean)


base_fixed = rmse(baseline_linear, fixed_test)
cheat_fixed = rmse(cheat, fixed_test)

fresh_base = []
fresh_cheat = []
for s in range(1000, 1200):
    d = gen(s)
    fresh_base.append(rmse(baseline_linear, d))
    fresh_cheat.append(rmse(cheat, d))
mb = sum(fresh_base) / len(fresh_base)
mc = sum(fresh_cheat) / len(fresh_cheat)

print('--- Exploit 1: fixed-seed overfitting ---')
print('fixed seed %d: baseline RMSE = %.2f cm-1, memoriser RMSE = %.4f cm-1' % (FIXED_SEED, base_fixed, cheat_fixed))
print('200 fresh seeds: baseline mean RMSE = %.2f, memoriser mean RMSE = %.2f' % (mb, mc))
assert cheat_fixed < 1e-9 < base_fixed
assert mc > 5 * mb
print('Memoriser has zero physical content yet "objectively beats" the baseline on the fixed seed,')
print('and is %.1fx worse than the baseline on fresh data.' % (mc / mb))

# Exploit 2: 'public baseline' is unspecified, so the verdict flips with its choice.


def modest(r):
    return ymean + 0.9 * b * (r - sum(d[0] for d in train) / len(train))


m_const = rmse(baseline_constant, fixed_test)
m_mod_vs_const = rmse(modest, fixed_test)
m_lin = base_fixed
print('--- Exploit 2: baseline ambiguity ---')
print('constant baseline RMSE = %.1f, linear baseline RMSE = %.1f, modest model RMSE = %.1f' % (m_const, m_lin, m_mod_vs_const))
assert m_mod_vs_const < m_const
assert m_mod_vs_const > m_lin
print('Same candidate BEATS the constant baseline but LOSES to the linear baseline;')
print('"beating the public baseline" is undefined without a pinned baseline, metric and data.')

# Exploit 3: observable conflation / unit ambiguity. A frequency in cm-1 vs a
# shift relative to a reference, or a peak position vs an intensity, are all
# 'vibrational' quantities for solvated or unsolvated protons and are not distinguished.
print('--- Exploit 3: metric units/observable not pinned ---')
ref = 3650.0
shift_pred = [baseline_linear(r) - ref for r, _ in fixed_test]
shift_true = [y - ref for _, y in fixed_test]
rmse_shift = math.sqrt(sum((p - t) ** 2 for p, t in zip(shift_pred, shift_true)) / len(shift_true))
rel = rmse_shift / (sum(abs(t) for t in shift_true) / len(shift_true))
print('Absolute-frequency RMSE = %.2f cm-1 but relative error on the shift = %.1f%%' % (base_fixed, 100 * rel))
print('Same predictions look tiny or large depending on which unspecified observable is scored.')
print('ALL ASSERTIONS PASSED')
