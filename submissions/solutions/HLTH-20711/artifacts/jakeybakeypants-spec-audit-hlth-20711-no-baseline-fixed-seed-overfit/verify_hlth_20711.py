import math
import random


def make_cohort(seed, n=400):
    r = random.Random(seed)
    rows = []
    for _ in range(n):
        lge = r.gauss(0.0, 1.0)
        p = 1.0 / (1.0 + math.exp(-(-1.5 + 1.0 * lge)))
        y = 1 if r.random() < p else 0
        rows.append((lge, y))
    return rows


def auc(scores, labels):
    pos = [s for s, l in zip(scores, labels) if l == 1]
    neg = [s for s, l in zip(scores, labels) if l == 0]
    if not pos or not neg:
        return 0.5
    wins = 0.0
    for a in pos:
        for b in neg:
            if a > b:
                wins += 1.0
            elif a == b:
                wins += 0.5
    return wins / (len(pos) * len(neg))


FIXED_SEED = 42
fixed = make_cohort(FIXED_SEED)
fixed_labels = [y for _, y in fixed]

# Honest public-baseline-style predictor: risk = LGE extent
base_fixed = auc([x for x, _ in fixed], fixed_labels)

# Gaming predictor: memorises the fixed-seed labels by patient index


def memorizer(idx):
    return float(fixed_labels[idx])


mem_fixed = auc([memorizer(i) for i in range(len(fixed))], fixed_labels)

base_fresh = []
mem_fresh = []
for s in range(1000, 1020):
    c = make_cohort(s)
    lab = [y for _, y in c]
    base_fresh.append(auc([x for x, _ in c], lab))
    mem_fresh.append(auc([memorizer(i) for i in range(len(c))], lab))

bf = sum(base_fresh) / len(base_fresh)
mf = sum(mem_fresh) / len(mem_fresh)

print('Fixed-seed (benchmark) AUC  baseline(LGE)=%.3f  memorizer=%.3f' % (base_fixed, mem_fixed))
print('Fresh-seed mean AUC (20)    baseline(LGE)=%.3f  memorizer=%.3f' % (bf, mf))
print('Memorizer beats baseline on fixed seed:', mem_fixed > base_fixed)
print('Memorizer loses to baseline on fresh seeds:', mf < bf)
assert mem_fixed > base_fixed
assert mf < bf
print('PROOF: fixed-seed criterion with no defined baseline/metric/held-out data rewards memorisation (AUC 1.0) with zero clinical signal.')
