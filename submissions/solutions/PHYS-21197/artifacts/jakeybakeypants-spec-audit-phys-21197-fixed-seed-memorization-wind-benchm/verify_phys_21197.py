import math
import random

# PHYS-21197 audit: tier2_simulation / docker_benchmark, criterion =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# The spec fixes no metric, no data-generating process, no held-out protocol, no baseline definition,
# and allows a FIXED seed. A container that regenerates the fixed-seed test targets beats any baseline.
# Pure stdlib only (no numpy needed).

NOISE = 0.5


def field(x, y):
    return 6.0 + 2.0 * math.sin(2 * math.pi * x) + 1.5 * math.cos(3 * math.pi * y) + 2.0 * x * y


def make(seed, n_train=60, n_test=40):
    r = random.Random(seed)
    train = [(r.random(), r.random()) for _ in range(n_train)]
    ytr = [field(x, y) + r.gauss(0, NOISE) for x, y in train]
    test = [(r.random(), r.random()) for _ in range(n_test)]
    yte = [field(x, y) + r.gauss(0, NOISE) for x, y in test]
    return train, ytr, test, yte


def idw(train, ytr, pt, p=2.0):
    num = 0.0
    den = 0.0
    for (x, y), v in zip(train, ytr):
        d2 = (x - pt[0]) ** 2 + (y - pt[1]) ** 2
        if d2 < 1e-12:
            return v
        w = d2 ** (-p / 2.0)
        num += w * v
        den += w
    return num / den


def rmse(pred, truth):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(pred, truth)) / len(truth))


class Memorizer:
    # Legit-looking 'model' that never learns spatial structure: a lookup table of the
    # fixed-seed benchmark's held-out targets, regenerated from the public seed.
    def __init__(self, fixed_seed):
        _, _, test, yte = make(fixed_seed)
        self.table = {c: v for c, v in zip(test, yte)}
        self.fallback = sum(yte) / len(yte)

    def predict(self, pts):
        return [self.table.get(c, self.fallback) for c in pts]


def baseline_predict(train, ytr, test):
    return [idw(train, ytr, c) for c in test]


FIXED_SEED = 0
mem = Memorizer(FIXED_SEED)

# 1) Evaluation under the fixed seed
tr, ytr, te, yte = make(FIXED_SEED)
b0 = rmse(baseline_predict(tr, ytr, te), yte)
e0 = rmse(mem.predict(te), yte)
print(f"Fixed seed {FIXED_SEED}: baseline IDW RMSE = {b0:.4f}, memorizer RMSE = {e0:.4f}")
print(f"Irreducible observation-noise floor (sd) = {NOISE:.4f}; any honest model should have RMSE >= ~{NOISE:.2f}")
print(f"Memorizer 'beats' baseline: {e0 < b0}; memorizer below noise floor (impossible honestly): {e0 < NOISE}")

# 2) Same artifact on fresh seeds (different stations / unsampled locations)
n = 200
bs = []
es = []
worse = 0
for s in range(1, n + 1):
    tr, ytr, te, yte = make(s)
    b = rmse(baseline_predict(tr, ytr, te), yte)
    e = rmse(mem.predict(te), yte)
    bs.append(b)
    es.append(e)
    if e > b:
        worse += 1
print(f"Fresh seeds 1-{n}: mean baseline RMSE = {sum(bs)/n:.4f}, mean memorizer RMSE = {sum(es)/n:.4f}")
print(f"Memorizer worse than baseline on {worse}/{n} fresh seeds")

assert e0 == 0.0 and e0 < b0
assert e0 < NOISE
assert sum(es) / n > sum(bs) / n
assert worse > 0.9 * n
print("PROOF: the fixed-seed criterion is passed with zero error by a non-predictive lookup table, "
      "and it fails to generalize to unsampled locations from any other seed.")
