import random
import math
from fractions import Fraction

# Stdlib-only demonstration (no third-party packages needed).
# PHYS-21292: calibrating a catchment-scale phosphorus model with high-frequency
# proxy data (turbidity, conductivity, ...). The catalog entry assigns it
# tier1_formal / exact_numeric_verifier / 'zero approximation'.

print('=== PHYS-21292 spec audit repro ===')

# ---------------------------------------------------------------
# 1. Non-identifiability: exact-arithmetic proof that distinct
#    parameter sets give bit-for-bit identical model output.
# ---------------------------------------------------------------
# Toy catchment model: C_t = (a*b) * Q_t/(Q_t+1), where a = mobilisable P pool
# scale and b = delivery coefficient. Only the product a*b is observable
# from stream concentration.
Q = [Fraction(t + 3, 2) for t in range(50)]


def model(a, b):
    return [(a * b) * q / (q + 1) for q in Q]


sets = [
    (Fraction(1), Fraction(6)),
    (Fraction(6), Fraction(1)),
    (Fraction(1, 100), Fraction(600)),
    (Fraction(100), Fraction(3, 50)),
    (Fraction(3), Fraction(2)),
]
ref = model(*sets[0])
all_equal = True
for a, b in sets:
    same = model(a, b) == ref
    all_equal = all_equal and same
    print('params a=%s b=%s -> output identical to reference (exact Fractions): %s' % (a, b, same))
assert all_equal
print('RESULT 1: 5 parameter sets spanning 4 orders of magnitude give ZERO-error exact fits.')
print('  An exact verifier cannot decide which parameter set is the "calibrated" answer.')

# ---------------------------------------------------------------
# 2. Exact-equality on floats rejects mathematically identical models.
# ---------------------------------------------------------------
a, b = 0.1, 0.3
mismatch = 0
N = 2000
for i in range(1, N + 1):
    x = i * 0.37
    if (a * b) * x != a * (b * x):
        mismatch += 1
print('RESULT 2: float-equal check rejects algebraically identical outputs in %d/%d cases' % (mismatch, N))
print('  0.1+0.1+0.1 == 0.3 ? %s' % (0.1 + 0.1 + 0.1 == 0.3))
assert mismatch > 0
print('  "Zero approximation" is undefined for an empirical float-valued hydrological model (no tolerance, no rational arithmetic spec).')

# ---------------------------------------------------------------
# 3. Fixed dataset / seed overfitting: a lookup table scores perfectly.
# ---------------------------------------------------------------


def make_data(seed, n=200):
    r = random.Random(seed)
    q = [math.exp(r.gauss(0, 0.8)) for _ in range(n)]
    turb = [math.exp(r.gauss(1, 0.7)) for _ in range(n)]
    tp = [0.05 * (qq ** -0.3) * tt + r.gauss(0, 0.01) for qq, tt in zip(q, turb)]
    return q, turb, tp


def rmse(p, o):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(p, o)) / len(o))


q0, t0, tp0 = make_data(12345)
memorised = list(tp0)  # hardcoded answers: no phosphorus physics at all


def cheat_model(q, turb, idx):
    return memorised[idx]


def true_model(q, turb, idx):
    return 0.05 * (q ** -0.3) * turb


for name, m in [('memorised-lookup', cheat_model), ('process-like model', true_model)]:
    pred = [m(q0[i], t0[i], i) for i in range(len(q0))]
    print('%-20s RMSE on fixed benchmark series (seed 12345): %.5f' % (name, rmse(pred, tp0)))

q1, t1, tp1 = make_data(999)
pred_cheat = [cheat_model(q1[i], t1[i], i) for i in range(len(q1))]
pred_true = [true_model(q1[i], t1[i], i) for i in range(len(q1))]
r_cheat = rmse(pred_cheat, tp1)
r_true = rmse(pred_true, tp1)
print('%-20s RMSE on unseen series  (seed 999):   %.5f' % ('memorised-lookup', r_cheat))
print('%-20s RMSE on unseen series  (seed 999):   %.5f' % ('process-like model', r_true))
assert r_cheat > 3 * r_true
print('RESULT 3: a hard-coded table achieves exact fit on the fixed benchmark and fails out-of-sample;')
print('  the spec states no held-out validation period, no dataset, no seed policy.')

# ---------------------------------------------------------------
# 4. Metric conflation: NSE vs log-NSE rank candidates oppositely.
# ---------------------------------------------------------------
obs = [1.0] * 9 + [20.0]
A = [3.0] * 9 + [20.0]   # good peak, poor baseflow
B = [1.0] * 9 + [12.0]   # good baseflow, poor peak


def nse(s, o):
    m = sum(o) / len(o)
    return 1 - sum((x - y) ** 2 for x, y in zip(s, o)) / sum((y - m) ** 2 for y in o)


def lognse(s, o):
    return nse([math.log(x) for x in s], [math.log(y) for y in o])


nA, nB = nse(A, obs), nse(B, obs)
lA, lB = lognse(A, obs), lognse(B, obs)
print('NSE    A=%.3f B=%.3f -> winner %s' % (nA, nB, 'A' if nA > nB else 'B'))
print('logNSE A=%.3f B=%.3f -> winner %s' % (lA, lB, 'A' if lA > lB else 'B'))
assert nA > nB and lB > lA
print('RESULT 4: ranking flips with the choice of goodness-of-fit metric; spec names none')
print('  (and no target: TP concentration vs load, event vs annual, proxy vs lab-grab samples).')

print('\nCONCLUSION: tier1_formal/exact_numeric_verifier with "zero approximation" is mismatched to an')
print('empirical, equifinal, noisy calibration problem; no formal claim, metric, data or identifiability constraint exists.')
