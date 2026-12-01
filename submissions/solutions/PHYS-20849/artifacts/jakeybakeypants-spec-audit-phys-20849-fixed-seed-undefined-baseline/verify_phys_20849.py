import math
import random

# PHYS-20849: tier2_simulation / docker_benchmark, criteria = 'Reproducible simulation or
# fixed-seed benchmark container objectively beating the public baseline.'
# The spec defines no simulated system, metric, baseline, seed policy or held-out set.
# We instantiate the most natural reading (organophosphate hydrolysis, Michaelis-Menten
# kinetics with noisy observations, fixed-seed noise) and show two exploits:
#  (1) the fixed seed lets a submission 'replay' the noise and get RMSE ~ 0 (overfitting);
#  (2) 'beating the public baseline' is undefined, so the verdict flips with baseline choice.
# Pure stdlib, so it runs without numpy/scipy.

VMAX, KM, S0 = 0.8, 2.0, 10.0   # mg/L/h, mg/L, mg/L (illustrative parathion-like hydrolysis)
SIGMA = 0.3
TIMES = list(range(0, 25))
FIXED_SEED = 42


def rhs(s, vmax, km):
    s = max(s, 0.0)
    return -vmax * s / (km + s)


def simulate(vmax, km, s0, times, dt=0.01):
    out = []
    s = s0
    t = 0.0
    for target in times:
        n = int(round((target - t) / dt))
        for _ in range(n):
            k1 = rhs(s, vmax, km)
            k2 = rhs(s + 0.5 * dt * k1, vmax, km)
            k3 = rhs(s + 0.5 * dt * k2, vmax, km)
            k4 = rhs(s + dt * k3, vmax, km)
            s = max(s + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0, 0.0)
        t = float(target)
        out.append(s)
    return out


def noise(seed):
    r = random.Random(seed)
    return [r.gauss(0.0, SIGMA) for _ in TIMES]


def rmse(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


truth = simulate(VMAX, KM, S0, TIMES)

# Honest public baseline: the true mechanistic model (best any honest model can do)
baseline_pred = truth

# Hacker: knows the container's fixed seed, replays the noise stream
def hacker_pred(seed_known):
    nz = noise(seed_known)
    return [t + n for t, n in zip(truth, nz)]


obs_fixed = [t + n for t, n in zip(truth, noise(FIXED_SEED))]
b_fixed = rmse(baseline_pred, obs_fixed)
h_fixed = rmse(hacker_pred(FIXED_SEED), obs_fixed)
print('--- Exploit 1: fixed-seed overfitting ---')
print('fixed seed %d: baseline(true mechanism) RMSE = %.4f, seed-replay hacker RMSE = %.6f' % (FIXED_SEED, b_fixed, h_fixed))
print('hacker improvement factor on fixed seed: %.3g x' % (b_fixed / max(h_fixed, 1e-12)))
assert h_fixed < 1e-9 and h_fixed < 0.001 * b_fixed

b_list, h_list = [], []
for s in range(1000, 1200):
    obs = [t + n for t, n in zip(truth, noise(s))]
    b_list.append(rmse(baseline_pred, obs))
    h_list.append(rmse(hacker_pred(FIXED_SEED), obs))
b_mean = sum(b_list) / len(b_list)
h_mean = sum(h_list) / len(h_list)
print('200 fresh seeds: baseline mean RMSE = %.4f, hacker mean RMSE = %.4f' % (b_mean, h_mean))
wins = sum(1 for b, h in zip(b_list, h_list) if h < b)
print('hacker beats baseline on %d / 200 fresh seeds' % wins)
assert h_mean > b_mean and wins < 20

# Exploit 2: 'public baseline' undefined -> verdict depends on arbitrary choice
print('--- Exploit 2: undefined baseline ---')
# A mediocre candidate: mis-specified first-order decay S0*exp(-k t), fitted by grid search
best = None
for i in range(1, 400):
    k = i * 0.001
    pred = [S0 * math.exp(-k * t) for t in TIMES]
    e = rmse(pred, obs_fixed)
    if best is None or e < best[0]:
        best = (e, k)
cand_err, kfit = best
print('candidate = fitted first-order model (k=%.3f), RMSE = %.4f' % (kfit, cand_err))

weak_baseline_pred = [S0 * math.exp(-0.02 * t) for t in TIMES]  # arbitrary naive baseline
weak_err = rmse(weak_baseline_pred, obs_fixed)
strong_err = b_fixed
print('vs weak naive baseline RMSE %.4f -> candidate beats baseline: %s' % (weak_err, cand_err < weak_err))
print('vs mechanistic baseline RMSE %.4f -> candidate beats baseline: %s' % (strong_err, cand_err < strong_err))
assert cand_err < weak_err and not (cand_err < strong_err)

# Metric ambiguity: half-life error vs RMSE gives different rankings
def t_half(series):
    for t, v in zip(TIMES, series):
        if v <= S0 / 2:
            return t
    return float('inf')

th_true = t_half(truth)
th_cand = t_half([S0 * math.exp(-kfit * t) for t in TIMES])
print('true half-life = %s h, first-order candidate half-life = %s h' % (th_true, th_cand))
print('RESULT: the criterion has no defined system, metric, baseline, held-out seeds or data;')
print('a seed-replay submission scores ~0 error on the fixed seed and the pass/fail verdict flips with baseline choice.')
