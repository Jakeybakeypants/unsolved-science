import math
import random

# PHYS-21068 repro: the criteria say 'fixed-seed benchmark container objectively
# beating the public baseline', but no system, metric, baseline or held-out seeds
# are defined. A controller that replays the known fixed-seed disturbance beats
# any honest baseline on that seed, yet is worse than the baseline on fresh seeds.
# Pure stdlib, no numpy needed.

DT = 0.01
N = 1000
K = 4.0
C = 0.4
SIGMA = 5.0
FIXED_SEED = 0


def disturbance(seed):
    rng = random.Random(seed)
    return [SIGMA * rng.gauss(0.0, 1.0) for _ in range(N)]


def simulate(controller, d):
    x, v = 0.0, 0.0
    sq = 0.0
    for t in range(N):
        u = controller(t, x, v)
        a = -K * x - C * v + u + d[t]
        v += a * DT
        x += v * DT
        sq += x * x
    return math.sqrt(sq / N)


def baseline(t, x, v):
    # public-style baseline: PD feedback
    return -10.0 * x - 3.0 * v


memorized = disturbance(FIXED_SEED)


def overfit(t, x, v):
    # no feedback: replays the known fixed-seed noise with opposite sign
    return -memorized[t]


d0 = disturbance(FIXED_SEED)
b0 = simulate(baseline, d0)
o0 = simulate(overfit, d0)
print("fixed seed %d: baseline RMS=%.6f overfit RMS=%.3e" % (FIXED_SEED, b0, o0))
assert o0 < b0 * 1e-6, "overfit should look perfect on the fixed seed"

seeds = list(range(1, 51))
bs = [simulate(baseline, disturbance(s)) for s in seeds]
os_ = [simulate(overfit, disturbance(s)) for s in seeds]
mb = sum(bs) / len(bs)
mo = sum(os_) / len(os_)
wins = sum(1 for a, b in zip(os_, bs) if a < b)
print("held-out seeds 1..50: baseline mean RMS=%.4f overfit mean RMS=%.4f" % (mb, mo))
print("overfit beats baseline on %d/50 held-out seeds" % wins)
print("fixed-seed 'improvement' factor: %.3e x better; held-out: %.2fx worse" % (b0 / max(o0, 1e-300), mo / mb))
assert mo > 1.5 * mb
assert wins == 0
print("PROOF: fixed-seed criterion is passed by a degenerate memorizing solution that is strictly worse in general.")
