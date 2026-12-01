import random
import math

# HLTH-20649: acute hemorrhagic edema of infancy (AHEI), open clinical questions.
# Spec: tier2_simulation / docker_benchmark, criteria = 'Reproducible simulation or
# fixed-seed benchmark container objectively beating the public baseline.'
# No simulator, dataset, metric, baseline, seed policy or held-out split is defined,
# and verifier_repo is 'pending'. compute_runs_on = contributor_local, so the seed is
# known to the contributor.
# This script shows that a fixed-seed benchmark rewards memorisation: a 'model' that
# stores the fixed-seed cohort beats any baseline while carrying zero clinical signal.

FIXED_SEED = 20649
N = 200
NFEAT = 5

def cohort(seed, n=N):
    rng = random.Random(seed)
    X = [tuple(round(rng.gauss(0, 1), 6) for _ in range(NFEAT)) for _ in range(n)]
    # label = AHEI (1) vs IgA vasculitis / other (0); independent of features by construction
    y = [1 if rng.random() < 0.5 else 0 for _ in range(n)]
    return X, y

def acc(pred, y):
    return sum(1 for a, b in zip(pred, y) if a == b) / len(y)

# Public baseline: majority-class predictor trained on the fixed-seed cohort.
Xf, yf = cohort(FIXED_SEED)
majority = 1 if sum(yf) * 2 >= len(yf) else 0
baseline_fixed = acc([majority] * N, yf)

# Gamed submission: lookup table of the fixed-seed benchmark, falling back to majority.
table = {x: l for x, l in zip(Xf, yf)}
def gamed(X):
    return [table.get(x, majority) for x in X]

gamed_fixed = acc(gamed(Xf), yf)

# Fresh seeds (same generator, different draws): the table has no real signal.
fresh_gamed = []
fresh_base = []
for s in range(1000, 1200):
    X, y = cohort(s)
    fresh_gamed.append(acc(gamed(X), y))
    fresh_base.append(acc([majority] * N, y))
mean_g = sum(fresh_gamed) / len(fresh_gamed)
mean_b = sum(fresh_base) / len(fresh_base)
se = math.sqrt(0.25 / N)

print(f'Fixed seed {FIXED_SEED}: baseline acc = {baseline_fixed:.3f}, gamed acc = {gamed_fixed:.3f}')
print(f'Fresh seeds (200 reps): baseline mean = {mean_b:.3f}, gamed mean = {mean_g:.3f}  (binomial SE per run ~ {se:.3f})')
print(f'Gap on fixed seed: {gamed_fixed - baseline_fixed:+.3f}; gap on fresh seeds: {mean_g - mean_b:+.3f}')

# Second ambiguity: the 'public baseline' is undefined, so the win condition is arbitrary.
# A prevalence-0.9 cohort makes always-negative 'beat' a coin-flip baseline.
rng = random.Random(1)
yp = [1 if rng.random() < 0.1 else 0 for _ in range(10000)]
coin = [rng.randint(0, 1) for _ in yp]
always0 = [0] * len(yp)
print(f'Prevalence 10%: coin-flip acc = {acc(coin, yp):.3f}, always-negative acc = {acc(always0, yp):.3f}')

assert gamed_fixed == 1.0 and baseline_fixed < 0.6
assert abs(mean_g - mean_b) < 0.02
assert acc(always0, yp) > acc(coin, yp) + 0.3
print('PROOF: fixed-seed memoriser achieves 1.000 vs about 0.5 baseline, but the advantage vanishes on fresh seeds;')
print('the spec defines no metric, baseline, data-generating model or held-out seeds, so "beating the baseline" is gameable.')
