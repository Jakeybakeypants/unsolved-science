import random

FIXED_SEED = 20318
PREV = [0.55, 0.30, 0.15]   # superficial-partial, deep-partial, full-thickness
MEANS = [1.0, 2.0, 3.0]
SD = 0.9


def gen(seed, n=300):
    rng = random.Random(seed)
    data = []
    for _ in range(n):
        u = rng.random()
        c = 0 if u < PREV[0] else (1 if u < PREV[0] + PREV[1] else 2)
        f = (round(rng.gauss(MEANS[c], SD), 6), round(rng.gauss(MEANS[c], SD), 6))
        data.append((f, c))
    return data


def acc(pred, data):
    return sum(1 for f, c in data if pred(f) == c) / len(data)


def macro_recall(pred, data):
    rec = []
    for k in range(3):
        items = [f for f, c in data if c == k]
        rec.append(sum(1 for f in items if pred(f) == k) / max(1, len(items)))
    return sum(rec) / 3, rec


def nearest_mean(f):
    m = (f[0] + f[1]) / 2
    return min(range(3), key=lambda k: abs(m - MEANS[k]))


def majority(f):
    return 0


# Memorising submission: lookup table built from the public fixed-seed benchmark data
table = {f: c for f, c in gen(FIXED_SEED)}


def memoriser(f):
    return table.get(f, 0)


rr = random.Random(1)


def uniform_random(f):
    return rr.randrange(3)


fixed = gen(FIXED_SEED)
fresh_seeds = list(range(1, 21))
fresh = [gen(s) for s in fresh_seeds]


def mean_fresh(p):
    return sum(acc(p, d) for d in fresh) / len(fresh)


print('=== Exploit 1: fixed-seed memorisation ===')
b_fixed = acc(nearest_mean, fixed)
m_fixed = acc(memoriser, fixed)
b_fresh = mean_fresh(nearest_mean)
m_fresh = mean_fresh(memoriser)
print('fixed seed : baseline acc=%.3f memoriser acc=%.3f' % (b_fixed, m_fixed))
print('fresh seeds: baseline acc=%.3f memoriser acc=%.3f' % (b_fresh, m_fresh))
assert m_fixed == 1.0 and m_fixed > b_fixed
assert m_fresh < b_fresh
print('Memoriser has zero diagnostic skill but "objectively beats the baseline" on the fixed seed.')

print('=== Exploit 2: undefined baseline/metric (prevalence gaming) ===')
u_acc = acc(uniform_random, fixed)
maj_acc = acc(majority, fixed)
mr, per = macro_recall(majority, fixed)
bmr, bper = macro_recall(nearest_mean, fixed)
print('uniform-random baseline acc=%.3f ; constant-majority acc=%.3f (beats it)' % (u_acc, maj_acc))
print('constant-majority macro-recall=%.3f, full-thickness recall=%.3f' % (mr, per[2]))
print('nearest-mean macro-recall=%.3f, full-thickness recall=%.3f' % (bmr, bper[2]))
assert maj_acc > u_acc
assert per[2] == 0.0
print('A constant predictor that never detects full-thickness burns beats a random baseline on accuracy,')
print('and loses to a real baseline: the verdict depends on the unspecified baseline and metric.')
print('LOOPHOLE CONFIRMED')
