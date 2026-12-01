import math
import random


def ranks(x):
    idx = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[idx[j + 1]] == x[idx[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[idx[k]] = avg
        i = j + 1
    return r


def pearson(a, b):
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    sa = sum((u - ma) ** 2 for u in a)
    sb = sum((v - mb) ** 2 for v in b)
    if sa == 0 or sb == 0:
        return float('nan')
    return sum((u - ma) * (v - mb) for u, v in zip(a, b)) / math.sqrt(sa * sb)


def spearman(a, b):
    return pearson(ranks(a), ranks(b))


def kendall(a, b):
    n = len(a)
    c = d = ta = tb = 0
    for i in range(n):
        for j in range(i + 1, n):
            da = a[i] - a[j]
            db = b[i] - b[j]
            if da == 0:
                ta += 1
            if db == 0:
                tb += 1
            if da * db > 0:
                c += 1
            elif da * db < 0:
                d += 1
    n0 = n * (n - 1) / 2.0
    tau_a = (c - d) / n0
    den = math.sqrt((n0 - ta) * (n0 - tb))
    tau_b = (c - d) / den if den > 0 else float('nan')
    return tau_a, tau_b


rng = random.Random(21497)
N = 102  # size of the D3R GC2 FXR affinity-ranking set
SIGMA = 0.4  # typical inter-assay log-unit error of experimental affinities

# PART 1: the ground truth is a noisy measurement, so exact reproduction is impossible
TRIALS = 300
rho_true_vs_meas = []
rho_rep_vs_rep = []
identical = 0
for _ in range(TRIALS):
    t = [rng.gauss(7.0, 1.0) for _ in range(N)]
    m1 = [x + rng.gauss(0, SIGMA) for x in t]
    m2 = [x + rng.gauss(0, SIGMA) for x in t]
    rho_true_vs_meas.append(spearman(t, m1))
    rho_rep_vs_rep.append(spearman(m1, m2))
    if ranks(m1) == ranks(m2):
        identical += 1
mean_a = sum(rho_true_vs_meas) / TRIALS
mean_b = sum(rho_rep_vs_rep) / TRIALS
print('PART1 noise ceiling (n=%d, sigma=%.1f log units)' % (N, SIGMA))
print('  mean Spearman, perfect predictor vs one measurement: %.3f' % mean_a)
print('  mean Spearman, replicate vs replicate: %.3f' % mean_b)
print('  trials with exactly identical ranking: %d / %d' % (identical, TRIALS))
assert identical == 0 and mean_a < 0.97
print('  => a zero-approximation / exact ranking check is unsatisfiable by physics;')
print('     the exact_numeric_verifier tier cannot define success without a tolerance.')

# PART 2: a fixed public label set allows a memorising lookup table to score exactly 1.0
ids = ['cmpd%03d' % i for i in range(N)]
labels = {c: rng.gauss(7.0, 1.0) for c in ids}


def lookup_predictor(cid):
    # no physics: returns leaked label if known, else a random guess
    return labels.get(cid, rng.gauss(7.0, 1.0))


fixed_pred = [lookup_predictor(c) for c in ids]
fixed_true = [labels[c] for c in ids]
rho_fixed = spearman(fixed_pred, fixed_true)
ta_fixed, _ = kendall(fixed_pred, fixed_true)
new_ids = ['new%03d' % i for i in range(N)]
new_true = [rng.gauss(7.0, 1.0) for _ in new_ids]
new_pred = [lookup_predictor(c) for c in new_ids]
rho_new = spearman(new_pred, new_true)
print('PART2 memorisation on fixed compound set')
print('  lookup table on fixed set: Spearman=%.3f Kendall tau-a=%.3f' % (rho_fixed, ta_fixed))
print('  same lookup on fresh compounds: Spearman=%.3f' % rho_new)
assert rho_fixed == 1.0 and abs(rho_new) < 0.35
print('  => an exact score on a fixed public set certifies nothing about predictive ability.')

# PART 3: tie handling and metric choice are unspecified
t = [rng.gauss(7.0, 1.0) for _ in range(N)]
cuts = sorted(t)
lo, hi = cuts[N // 3], cuts[2 * N // 3]
binned = [0 if x < lo else (1 if x < hi else 2) for x in t]
const = [5.0] * N
sp_b = spearman(binned, t)
ka_b, kb_b = kendall(binned, t)
ka_c, kb_c = kendall(const, t)
print('PART3 tie / metric ambiguity')
print('  3-bin oracle: Spearman=%.3f tau-a=%.3f tau-b=%.3f' % (sp_b, ka_b, kb_b))
print('  constant prediction: Spearman=%s tau-a=%.3f tau-b=%s' % (spearman(const, t), ka_c, kb_c))
assert ka_b < kb_b - 0.1 and math.isnan(spearman(const, t))
print('  => the same submission scores differently under tau-a vs tau-b; a constant gives')
print('     NaN (silently coerced to 0 or a pass by naive code) under Spearman and tau-b.')
print('LOOPHOLE CONFIRMED')
