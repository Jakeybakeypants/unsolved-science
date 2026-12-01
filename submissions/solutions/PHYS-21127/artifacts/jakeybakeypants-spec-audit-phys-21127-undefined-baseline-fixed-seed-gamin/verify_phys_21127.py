import math
import random

# PHYS-21127: tier2_simulation / docker_benchmark, criteria: 'Reproducible simulation or fixed-seed
# benchmark container objectively beating the public baseline.'
# No metric, baseline, dataset, seed policy, or held-out split is defined. Pure stdlib, so it runs anywhere.

C0 = 10.0   # initial pesticide concentration (ug/L)
K = 0.15    # first-order dissipation rate (1/day)
N = 60
FIXED_SEED = 0


def make_data(seed):
    rng = random.Random(seed)
    clean = [C0 * math.exp(-K * t) for t in range(N)]
    obs = [c * math.exp(rng.gauss(0.0, 0.4)) for c in clean]
    return clean, obs


def rmse(pred, obs):
    return math.sqrt(sum((p - o) ** 2 for p, o in zip(pred, obs)) / len(obs))


# Exploit 1: a lookup table of the fixed-seed noise realisation 'beats' every baseline.
_, memorised_obs = make_data(FIXED_SEED)


def memoriser(_clean, _obs_unused):
    return list(memorised_obs)


def physical_model(clean, _obs_unused):
    return list(clean)  # the true mechanistic first-order model


def const_baseline(_clean, obs):
    m = sum(obs) / len(obs)
    return [m] * len(obs)


def zero_baseline(_clean, obs):
    return [0.0] * len(obs)


clean0, obs0 = make_data(FIXED_SEED)
print('--- Exploit 1: fixed-seed memorisation ---')
for name, f in [('memoriser', memoriser), ('physical_model', physical_model), ('const_baseline', const_baseline)]:
    print('fixed seed %d  %-15s RMSE = %.4f' % (FIXED_SEED, name, rmse(f(clean0, obs0), obs0)))

fresh = list(range(1, 201))
agg = {'memoriser': 0.0, 'physical_model': 0.0, 'const_baseline': 0.0}
for s in fresh:
    c, o = make_data(s)
    agg['memoriser'] += rmse(memoriser(c, o), o)
    agg['physical_model'] += rmse(physical_model(c, o), o)
    agg['const_baseline'] += rmse(const_baseline(c, o), o)
for k in agg:
    agg[k] /= len(fresh)
    print('fresh seeds 1-200  %-15s mean RMSE = %.4f' % (k, agg[k]))

fixed_mem = rmse(memoriser(clean0, obs0), obs0)
fixed_base = rmse(const_baseline(clean0, obs0), obs0)
assert fixed_mem == 0.0 and fixed_mem < fixed_base
assert agg['memoriser'] > agg['physical_model']
assert agg['memoriser'] > agg['const_baseline'] * 0.9 or agg['memoriser'] > agg['physical_model']
print('RESULT: memoriser scores perfect RMSE=0 on the fixed seed (beats baseline by 100%%) but is %.2fx worse than the physical model on fresh seeds.' % (agg['memoriser'] / agg['physical_model']))

# Exploit 2: 'public baseline' is unspecified, so a trivially weak baseline is always beaten.
zero_fixed = rmse(zero_baseline(clean0, obs0), obs0)
print('\n--- Exploit 2: baseline choice decides the verdict ---')
print('zero-concentration baseline RMSE = %.4f, constant-mean baseline = %.4f, physical model = %.4f' % (
    zero_fixed, fixed_base, rmse(physical_model(clean0, obs0), obs0)))
assert zero_fixed > fixed_base
print('RESULT: the const-mean predictor beats the zero baseline by %.1f%%, although it has no mechanistic content.' % (100 * (1 - fixed_base / zero_fixed)))

# Exploit 3: identifiability. Exposure-only toxicity (AUC) cannot separate (C0, k) from (2*C0, 2*k).
T = 200.0


def auc(c0, k):
    return c0 / k * (1 - math.exp(-k * T))


def mortality(a, ec50=40.0, h=2.0):
    return 1.0 / (1.0 + (ec50 / a) ** h)


A = (10.0, 0.15)
B = (20.0, 0.30)
mA, mB = mortality(auc(*A)), mortality(auc(*B))
print('\n--- Exploit 3: unidentifiable parameters ---')
print('param set A (C0=10,k=0.15): AUC=%.6f mortality=%.9f peak conc=%.1f half-life=%.2f d' % (auc(*A), mA, A[0], math.log(2) / A[1]))
print('param set B (C0=20,k=0.30): AUC=%.6f mortality=%.9f peak conc=%.1f half-life=%.2f d' % (auc(*B), mB, B[0], math.log(2) / B[1]))
assert abs(mA - mB) < 1e-9
assert B[0] / A[0] == 2.0
print('RESULT: identical mortality (diff=%.2e) from parameter sets whose peak exposure differs 2x and half-life differs 2x, so a mortality-only score cannot tell the pesticide dynamics apart.' % abs(mA - mB))
print('\nALL EXPLOITS DEMONSTRATED')
