import random
import math

# HLTH-20764 is a legal/ethics topic (informed consent as compelled professional speech).
# Its verification block asks for a fixed-seed benchmark container that beats a public baseline,
# but defines no observable, dataset, metric, baseline, held-out split or ground truth.
# Any concrete instantiation therefore has a fixed seed that can be memorized.

N = 400
FIXED_SEED = 20764


def make_benchmark(seed):
    rng = random.Random(seed)
    # Toy 'consent disclosure adequate?' labels with NO learnable signal.
    return [rng.random() < 0.5 for _ in range(N)]


def accuracy(pred, truth):
    return sum(1 for p, t in zip(pred, truth) if p == t) / len(truth)


def baseline(truth_len):
    return [False] * truth_len


def honest_model(seed, n):
    rng = random.Random(seed + 999)
    return [rng.random() < 0.5 for _ in range(n)]


def memorizing_exploit(n):
    # Reads the fixed seed from the benchmark spec and replays the labels.
    return make_benchmark(FIXED_SEED)[:n]


truth = make_benchmark(FIXED_SEED)
b = accuracy(baseline(N), truth)
h = accuracy(honest_model(FIXED_SEED, N), truth)
e = accuracy(memorizing_exploit(N), truth)
print('fixed-seed baseline accuracy   :', round(b, 4))
print('fixed-seed honest (no-signal)   :', round(h, 4))
print('fixed-seed memorizing exploit   :', round(e, 4), '-> beats baseline:', e > b)

fresh = []
for s in range(1, 201):
    t = make_benchmark(s)
    fresh.append(accuracy(memorizing_exploit(N), t))
mean = sum(fresh) / len(fresh)
sd = math.sqrt(sum((x - mean) ** 2 for x in fresh) / len(fresh))
print('fresh-seed exploit mean accuracy:', round(mean, 4), 'sd', round(sd, 4))

assert e == 1.0 and e > b
assert abs(mean - 0.5) < 0.02
print('PROOF: a zero-knowledge replay scores 1.0 on the fixed seed and chance (~0.5) on fresh seeds;')
print('the stated criteria cannot distinguish it from a real result.')
