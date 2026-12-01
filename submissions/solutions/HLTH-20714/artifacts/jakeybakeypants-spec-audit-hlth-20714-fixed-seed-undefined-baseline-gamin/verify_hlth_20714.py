import math, random

N = 300
BENCH_SEED = 20714


def gen(seed):
    r = random.Random(seed)
    xs, ys = [], []
    for _ in range(N):
        x = r.gauss(0, 1)  # toy EBV-titer-like covariate
        p = 1 / (1 + math.exp(-(-1 + 0.5 * x)))
        xs.append(x)
        ys.append(1 if r.random() < p else 0)
    return xs, ys


def auc(s, y):
    n = len(s)
    idx = sorted(range(n), key=lambda i: s[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and s[idx[j + 1]] == s[idx[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[idx[k]] = (i + j) / 2 + 1
        i = j + 1
    npos = sum(y)
    nneg = n - npos
    sr = sum(rk for rk, l in zip(ranks, y) if l)
    return (sr - npos * (npos + 1) / 2) / (npos * nneg)


bx, by = gen(BENCH_SEED)
leaked = [float(v) for v in by]


def honest(xs):
    return list(xs)


def cheater(xs):
    # memorised labels of the public fixed-seed benchmark
    return list(leaked)


def noise_model(seed):
    def f(xs):
        r = random.Random(seed)
        return [r.random() for _ in xs]
    return f


print('=== HLTH-20714 spec audit: fixed-seed benchmark vs undefined baseline ===')
b_h = auc(honest(bx), by)
b_c = auc(cheater(bx), by)
print('Fixed-seed benchmark AUC  honest(titer): %.3f   label-memorising cheater: %.3f' % (b_h, b_c))

fresh = [s for s in range(1, 201)]
h_f, c_f = [], []
for s in fresh:
    xs, ys = gen(s)
    h_f.append(auc(honest(xs), ys))
    c_f.append(auc(cheater(xs), ys))
mh = sum(h_f) / len(h_f)
mc = sum(c_f) / len(c_f)
print('Fresh seeds (n=200)      honest mean AUC: %.3f   cheater mean AUC: %.3f' % (mh, mc))

# Seed-search gaming: pure noise model, pick the best internal seed on the fixed benchmark
best_seed, best_auc = None, -1.0
for s in range(400):
    a = auc(noise_model(s)(bx), by)
    if a > best_auc:
        best_seed, best_auc = s, a
noise_f = []
for s in fresh:
    xs, ys = gen(s)
    noise_f.append(auc(noise_model(best_seed)(xs), ys))
mn = sum(noise_f) / len(noise_f)
print('Cherry-picked noise model (seed %d): fixed-seed AUC %.3f vs trivial baseline 0.500; fresh-seed mean AUC %.3f' % (best_seed, best_auc, mn))

# The pass/fail verdict depends entirely on which 'public baseline' is chosen (undefined in spec)
for name, bval in [('prevalence-only baseline (AUC 0.5)', 0.5), ('titer-logistic baseline', b_h)]:
    print('Cheater beats %-36s: %s' % (name, b_c > bval))
    print('Noise-search beats %-32s: %s' % (name, best_auc > bval))

assert b_c == 1.0 and b_c > b_h
assert mc < 0.56 < mh
assert best_auc > 0.57 and abs(mn - 0.5) < 0.03
print('PROOF: a fixed-seed benchmark that must "objectively beat the public baseline" is passed by a')
print('label-memorising or seed-searched model with zero generalisable signal; the spec names no')
print('baseline, metric, dataset, seed policy, or held-out set, so the verdict is arbitrary.')
