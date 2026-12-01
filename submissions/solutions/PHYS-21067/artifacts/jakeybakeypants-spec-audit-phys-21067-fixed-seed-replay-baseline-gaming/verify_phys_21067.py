import math
import random

# Toy stand-in for a 'fixed-seed benchmark container' for PHYS-21067:
# predict Cs-137 crop activity from soil deposition with lognormal soil-to-plant transfer noise.
SEED = 2024
N = 200
TF_MEDIAN = 0.05
SIGMA = 0.8


def make_data(seed):
    rng = random.Random(seed)
    xs, ys = [], []
    for _ in range(N):
        dep = rng.uniform(10.0, 1000.0)
        tf = TF_MEDIAN * math.exp(rng.gauss(0.0, SIGMA))
        xs.append(dep)
        ys.append(dep * tf)
    return xs, ys


def rmse(pred, ys):
    return math.sqrt(sum((p - y) ** 2 for p, y in zip(pred, ys)) / len(ys))


def baseline(xs):
    # public baseline: constant median transfer factor
    return [TF_MEDIAN * x for x in xs]


def honest(xs):
    # physically optimal for MSE: lognormal mean transfer factor
    k = TF_MEDIAN * math.exp(SIGMA ** 2 / 2.0)
    return [k * x for x in xs]


def replay_exploit(xs):
    # No physics: regenerate the benchmark's hidden noise stream from the known fixed seed.
    rng = random.Random(SEED)
    out = []
    for x in xs:
        rng.uniform(10.0, 1000.0)
        tf = TF_MEDIAN * math.exp(rng.gauss(0.0, SIGMA))
        out.append(x * tf)
    return out


xs, ys = make_data(SEED)
b = rmse(baseline(xs), ys)
h = rmse(honest(xs), ys)
e = rmse(replay_exploit(xs), ys)
print(f'FIXED SEED {SEED}: baseline RMSE={b:.4f} honest RMSE={h:.4f} replay-exploit RMSE={e:.3e}')
print(f'exploit improvement over baseline on fixed seed: {b / max(e, 1e-300):.3e}x')

held_b, held_e, held_h = [], [], []
for s in range(1, 21):
    hx, hy = make_data(s)
    held_b.append(rmse(baseline(hx), hy))
    held_h.append(rmse(honest(hx), hy))
    held_e.append(rmse(replay_exploit(hx), hy))
mb = sum(held_b) / len(held_b)
mh = sum(held_h) / len(held_h)
me = sum(held_e) / len(held_e)
print(f'HELD-OUT seeds 1-20 mean RMSE: baseline={mb:.4f} honest={mh:.4f} replay-exploit={me:.4f}')

assert e < 1e-9 < b, 'exploit should be exact on the fixed seed'
assert me > mb, 'exploit should be worse than baseline on held-out seeds'
print('PROOF: a zero-physics seed-replay passes a fixed-seed beat-the-baseline criterion (error ~0) yet is worse than the baseline on fresh seeds.')
