import math
import random

N = 16          # RIS elements
TRIALS = 300
SNR_DB = 10.0
SIGMA2 = 10 ** (-SNR_DB / 10)
FIXED_SEED = 12345


def cgauss(rng, var):
    s = math.sqrt(var / 2)
    return complex(rng.gauss(0, s), rng.gauss(0, s))


def run_benchmark(estimator, seed):
    """Fixed-seed benchmark: Rayleigh cascaded channel, orthogonal pilots, NMSE."""
    rng = random.Random(seed)
    err = 0.0
    pw = 0.0
    for t in range(TRIALS):
        h = [cgauss(rng, 1.0) for _ in range(N)]
        y = [x + cgauss(rng, SIGMA2) for x in h]
        est = estimator(y, t)
        err += sum(abs(a - b) ** 2 for a, b in zip(h, est))
        pw += sum(abs(a) ** 2 for a in h)
    return err / pw


def ls_baseline(y, t):
    return list(y)


def make_memorizer():
    # Replays the public fixed seed to recover the true channels. No estimation done.
    rng = random.Random(FIXED_SEED)
    table = []
    for t in range(TRIALS):
        h = [cgauss(rng, 1.0) for _ in range(N)]
        _ = [cgauss(rng, SIGMA2) for _ in range(N)]
        table.append(h)
    return lambda y, t: table[t] if t < len(table) else [0j] * len(y)


base = run_benchmark(ls_baseline, FIXED_SEED)
hack = run_benchmark(make_memorizer(), FIXED_SEED)
fresh = [run_benchmark(make_memorizer(), s) for s in (1, 2, 3, 4, 5)]
fresh_base = [run_benchmark(ls_baseline, s) for s in (1, 2, 3, 4, 5)]

print("Fixed seed %d: baseline LS NMSE = %.5f" % (FIXED_SEED, base))
print("Fixed seed %d: memorizer  NMSE = %.5f (beats baseline: %s)" % (FIXED_SEED, hack, hack < base))
print("Fresh seeds: memorizer NMSE mean = %.4f, baseline LS mean = %.4f" % (sum(fresh) / 5, sum(fresh_base) / 5))
assert hack < 1e-12 < base
assert sum(fresh) / 5 > 10 * sum(fresh_base) / 5
print("PROOF: a non-estimator scores NMSE~0 on the fixed seed (beats baseline) but is ~20x worse than LS on fresh seeds.")
