import random
import math

# Stdlib-only demonstration (no numpy needed).
# HLTH-20229 verification: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating
# the public baseline.' No simulator, metric, baseline, margin, seed policy or
# hidden test set is defined; verifier_repo is 'pending'; compute is contributor_local.
# We model the weakest reasonable instantiation: a fixed-seed binary benchmark
# scored by accuracy against a trivial public baseline.

N = 40            # records in the benchmark instance
FIXED_SEED = 1234 # the 'fixed seed' of the benchmark container
MARGIN = 0.15     # a seemingly meaningful improvement


def make_data(seed, n=N):
    r = random.Random(seed)
    # Outcome carries NO learnable signal from the features: features are pure noise.
    feats = [r.random() for _ in range(n)]
    labels = [r.randint(0, 1) for _ in range(n)]
    return feats, labels


def acc(pred, labels):
    return sum(1 for p, y in zip(pred, labels) if p == y) / len(labels)


def baseline(feats):
    return [0] * len(feats)  # trivial public baseline: always predict 0


def coin_candidate(feats, seed):
    r = random.Random(seed * 7919 + 13)  # no-skill candidate, independent of labels
    return [r.randint(0, 1) for _ in feats]


# ---- Exploit 1: seed shopping (contributor_local compute, seed free to choose) ----
seeds = range(1, 5001)
wins = 0
best = None
for s in seeds:
    f, y = make_data(s)
    b = acc(baseline(f), y)
    c = acc(coin_candidate(f, s), y)
    if c - b >= MARGIN:
        wins += 1
        if best is None or (c - b) > best[1]:
            best = (s, c - b, b, c)
print('Exploit 1: seed shopping with a NO-SKILL random-coin candidate')
print('  seeds tried: %d, seeds where coin beats baseline by >= %.2f: %d (%.1f%%)'
      % (len(seeds), MARGIN, wins, 100.0 * wins / len(seeds)))
print('  best seed=%d baseline_acc=%.3f coin_acc=%.3f advantage=%+.3f'
      % (best[0], best[2], best[3], best[1]))
assert wins > 0

# ---- Exploit 2: memorisation of the fixed-seed instance ----
f0, y0 = make_data(FIXED_SEED)
lookup = {round(x, 12): lab for x, lab in zip(f0, y0)}  # hard-coded answer table


def memorizer(feats):
    return [lookup.get(round(x, 12), 0) for x in feats]


b0 = acc(baseline(f0), y0)
m0 = acc(memorizer(f0), y0)
print('Exploit 2: memoriser on the fixed-seed benchmark (seed=%d)' % FIXED_SEED)
print('  baseline_acc=%.3f memoriser_acc=%.3f -> passes criterion: %s'
      % (b0, m0, m0 > b0 + MARGIN))
assert m0 == 1.0 and m0 > b0 + MARGIN

fresh = list(range(10001, 10501))
mem_adv = []
for s in fresh:
    f, y = make_data(s)
    mem_adv.append(acc(memorizer(f), y) - acc(baseline(f), y))
mean_adv = sum(mem_adv) / len(mem_adv)
sd = math.sqrt(sum((a - mean_adv) ** 2 for a in mem_adv) / (len(mem_adv) - 1))
print('  on %d fresh seeds memoriser advantage over baseline: mean=%+.4f sd=%.3f'
      % (len(fresh), mean_adv, sd))
assert abs(mean_adv) < 0.05

# ---- Exploit 3: seed-shopped coin on fresh seeds has zero real advantage ----
s_best = best[0]
adv = []
for s in fresh:
    f, y = make_data(s)
    adv.append(acc(coin_candidate(f, s_best + s), y) - acc(baseline(f), y))
print('Exploit 3: the shopped no-skill candidate on fresh seeds: mean advantage=%+.4f'
      % (sum(adv) / len(adv)))
assert abs(sum(adv) / len(adv)) < 0.05

print('CONCLUSION: the criterion (beat the public baseline on a fixed-seed benchmark) is')
print('  satisfied by a lookup table or a no-skill coin with a lucky seed; true skill is zero.')
print('  The criterion also names no metric, baseline, margin, held-out data or CI.')
