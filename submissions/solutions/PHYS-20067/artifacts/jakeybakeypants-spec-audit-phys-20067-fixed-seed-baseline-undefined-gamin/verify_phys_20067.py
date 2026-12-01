import math
import random

SEED = 2024
K_TRUE = 0.5


def gen(seed, n=24):
    r = random.Random(seed)
    ts = [0.25 * i for i in range(n)]
    obs = [math.exp(-K_TRUE * t) * (1 + 0.05 * r.gauss(0, 1)) for t in ts]
    return ts, obs


def rmse(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


def honest(ts, obs):
    num = sum(t * math.log(y) for t, y in zip(ts, obs))
    den = sum(t * t for t in ts)
    k = -num / den
    return [math.exp(-k * t) for t in ts], k


def cheater(ts, seed=SEED):
    # no physics, no parameter: replays the fixed-seed noise realization
    return gen(seed)[1]


ts, obs = gen(SEED)
naive_base = [math.exp(-0.4 * t) for t in ts]
h_pred, k_hat = honest(ts, obs)
c_pred = cheater(ts)

print('fixed-seed benchmark RMSE vs benchmark data:')
print('  naive public baseline (k=0.4): %.5f' % rmse(naive_base, obs))
print('  honest physical fit (k=%.4f): %.5f' % (k_hat, rmse(h_pred, obs)))
print('  memorizing cheater (no model): %.5f' % rmse(c_pred, obs))

assert rmse(c_pred, obs) < rmse(h_pred, obs) < rmse(naive_base, obs)
assert rmse(c_pred, obs) == 0.0

he, ce = [], []
for s in range(1000, 1200):
    t2, o2 = gen(s)
    he.append(rmse(honest(t2, o2)[0], o2))
    ce.append(rmse(cheater(t2), o2))
mh = sum(he) / len(he)
mc = sum(ce) / len(ce)
print('fresh-seed mean RMSE (200 seeds):')
print('  honest: %.5f   cheater: %.5f   ratio cheater/honest: %.2f' % (mh, mc, mc / mh))
assert mc > 1.5 * mh
print('PROOF: fixed-seed scoring with no defined baseline or held-out data rewards memorization (RMSE 0) over the correct model; the ranking reverses on fresh seeds.')
