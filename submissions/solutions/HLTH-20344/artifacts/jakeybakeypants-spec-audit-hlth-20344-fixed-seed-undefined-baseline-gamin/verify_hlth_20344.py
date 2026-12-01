import math
import random

# Stdlib-only demonstration (no numpy/scipy needed).
# HLTH-20344 declares tier2_simulation / docker_benchmark with criteria
# 'Reproducible simulation or fixed-seed benchmark container objectively beating
# the public baseline.' But the spec defines no simulator, no data-generating
# model, no metric, no public baseline, and no held-out seeds. The source paper
# is a clinical question (ypN+ lymph node metastasis after neoadjuvant therapy
# in extraperitoneal rectal cancer), which a simulation cannot ground.
# A fixed-seed benchmark is therefore gameable by memorising that seed.

FIXED_SEED = 12345
N = 300


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


def make_cohort(seed, n=N):
    # Hypothetical stand-in simulator: one risk feature, ~25% ypN+ prevalence.
    rng = random.Random(seed)
    xs, ys = [], []
    for _ in range(n):
        x = rng.gauss(0.0, 1.0)
        p = sigmoid(-1.4 + 0.9 * x)
        y = 1 if rng.random() < p else 0
        xs.append(x)
        ys.append(y)
    return xs, ys


def auc(scores, labels):
    # Mann-Whitney AUC with average ranks for ties.
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    ranks = [0.0] * len(scores)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and scores[order[j + 1]] == scores[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    n1 = sum(labels)
    n0 = len(labels) - n1
    if n1 == 0 or n0 == 0:
        return float('nan')
    r1 = sum(r for r, y in zip(ranks, labels) if y == 1)
    return (r1 - n1 * (n1 + 1) / 2.0) / (n1 * n0)


# Honest model: uses the feature. Its true discrimination is modest.
def honest_score(x):
    return x


# Cheating 'solution': at build time it re-runs the public fixed-seed generator
# and stores the labels in a lookup table. It has no clinical knowledge.
xs0, ys0 = make_cohort(FIXED_SEED)
MEMO = dict(zip(xs0, ys0))


def cheat_score(x):
    return float(MEMO.get(x, 0.5))


# 1) On the fixed-seed benchmark the cheater 'objectively beats' any baseline.
h_fixed = auc([honest_score(x) for x in xs0], ys0)
c_fixed = auc([cheat_score(x) for x in xs0], ys0)
print('FIXED seed %d: honest AUC=%.3f  memorising-cheater AUC=%.3f' % (FIXED_SEED, h_fixed, c_fixed))

# 2) On fresh seeds the cheater collapses to chance.
h_list, c_list = [], []
for s in range(1000, 1100):
    xs, ys = make_cohort(s)
    a_h = auc([honest_score(x) for x in xs], ys)
    a_c = auc([cheat_score(x) for x in xs], ys)
    if not math.isnan(a_h):
        h_list.append(a_h)
        c_list.append(a_c)
mh = sum(h_list) / len(h_list)
mc = sum(c_list) / len(c_list)
print('FRESH seeds (n=%d): honest mean AUC=%.3f  cheater mean AUC=%.3f' % (len(h_list), mh, mc))

# 3) The undefined 'public baseline': a constant predictor gets different
# values under different unspecified metrics (AUC vs accuracy), so 'beating the
# baseline' is ambiguous.
prev = sum(ys0) / len(ys0)
const_acc = 1.0 - prev
const_auc = auc([0.0] * len(ys0), ys0)
print('Prevalence ypN+ = %.3f; constant-negative accuracy = %.3f; constant AUC = %.3f' % (prev, const_acc, const_auc))
print('A model scoring accuracy %.3f is >baseline under AUC-only but not under accuracy.' % (const_acc - 0.01))

assert c_fixed == 1.0, c_fixed
assert h_fixed < 0.85
assert abs(mc - 0.5) < 0.01
assert mh > 0.6
assert c_fixed - mc > 0.45
print('PROOF: fixed-seed score gap (cheater - honest) = %.3f, but fresh-seed gap = %.3f' % (c_fixed - h_fixed, mc - mh))
print('PASS: fixed-seed benchmark rewards memorisation with zero real predictive value.')
