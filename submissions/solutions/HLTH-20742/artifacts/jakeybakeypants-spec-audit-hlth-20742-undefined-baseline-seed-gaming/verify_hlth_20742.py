import random
import math

# HLTH-20742 spec audit: the verification criteria say only
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# No dataset, metric, baseline value, hold-out protocol or significance rule is defined.
# This script (stdlib only) shows that a pure-noise 'model' passes by seed search on a fixed cohort.

N = 60            # small preliminary-style cohort
NPOS = 15         # patients with a monogenic cause (LPL/APOC2/APOA5/GPIHBP1/LMF1 etc.)
labels = [1] * NPOS + [0] * (N - NPOS)   # one fixed benchmark cohort


def auc(scores, y):
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    rank_sum = 0.0
    for r, i in enumerate(order, start=1):
        if y[i] == 1:
            rank_sum += r
    n1 = sum(y)
    n0 = len(y) - n1
    return (rank_sum - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def noise_scores(seed):
    rng = random.Random(seed)
    return [rng.random() for _ in range(N)]   # contains NO genotype information


# 1) Seed search on the fixed cohort ('fixed-seed benchmark').
NSEEDS = 3000
best_seed, best_auc = None, -1.0
aucs = []
for s in range(NSEEDS):
    a = auc(noise_scores(s), labels)
    aucs.append(a)
    if a > best_auc:
        best_seed, best_auc = s, a
mean_auc = sum(aucs) / len(aucs)
sd = math.sqrt(sum((a - mean_auc) ** 2 for a in aucs) / len(aucs))
print(f'noise-model AUC over {NSEEDS} seeds: mean={mean_auc:.3f} sd={sd:.3f}')
print(f'best seed={best_seed} AUC={best_auc:.3f}  (pure random numbers)')

# 2) Because the baseline is unspecified, any plausible choice can be used.
baselines = {'chance AUC 0.50': 0.50, 'TG-threshold clinical rule 0.65': 0.65, 'hypothetical panel score 0.75': 0.75}
for name, b in baselines.items():
    verdict = 'BEATS' if best_auc > b else 'does not beat'
    print(f'  seed-picked noise {verdict} baseline [{name}]')

# 3) Same scores on fresh cohorts (permuted labels) collapse to chance.
rng = random.Random(12345)
sc = noise_scores(best_seed)
held = []
for _ in range(2000):
    y = labels[:]
    rng.shuffle(y)
    held.append(auc(sc, y))
held_mean = sum(held) / len(held)
print(f'held-out mean AUC of the winning seed over 2000 fresh cohorts: {held_mean:.3f}')

# 4) Empirical p-value of the winner under a single pre-registered seed: sd ~ 0.087,
#    but the search makes passing nearly guaranteed for any baseline below ~0.75.
frac_over_065 = sum(1 for a in aucs if a > 0.65) / NSEEDS
print(f'fraction of random seeds already above 0.65: {frac_over_065:.4f}')

assert best_auc >= 0.75, best_auc
assert 0.45 < held_mean < 0.55, held_mean
assert best_auc - held_mean > 0.25
print('PROOF: a zero-information model beats unspecified baselines by seed selection on the fixed cohort; it is at chance on fresh cohorts.')
