import math
import random

# Toy stand-in for rigid-macrocycle docking (D3R GC4 style): a symmetric 12-atom ring,
# a Gaussian-well pocket scoring function, a seeded stochastic hill-climb docker,
# and a pose-RMSD success criterion (< 2.0 A). Pure stdlib.

N = 12
R = 3.0
SIGMA = 0.8
BASE = [(R * math.cos(2 * math.pi * k / N), R * math.sin(2 * math.pi * k / N)) for k in range(N)]


def place(x, y, th):
    c, s = math.cos(th), math.sin(th)
    return [(c * px - s * py + x, s * px + c * py + y) for px, py in BASE]


CRYSTAL = place(1.0, 0.5, 0.3)


def score(pose):
    t = 0.0
    k = 1.0 / (2 * SIGMA * SIGMA)
    for px, py in pose:
        for wx, wy in CRYSTAL:
            t -= math.exp(-((px - wx) ** 2 + (py - wy) ** 2) * k)
    return t


def dock(seed):
    rng = random.Random(seed)
    x = rng.uniform(-7, 7)
    y = rng.uniform(-7, 7)
    th = rng.uniform(0, 2 * math.pi)
    best = score(place(x, y, th))
    step = 0.25
    for _ in range(200):
        nx = x + rng.gauss(0, step)
        ny = y + rng.gauss(0, step)
        nt = th + rng.gauss(0, step * 0.5)
        sc = score(place(nx, ny, nt))
        if sc < best:
            best, x, y, th = sc, nx, ny, nt
        step *= 0.985
    return place(x, y, th), best


def rmsd_naive(a, b):
    return math.sqrt(sum((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 for p, q in zip(a, b)) / len(a))


def rmsd_sym(a, b):
    # symmetry-corrected: minimum over the 12 cyclic relabelings of the ring
    return min(rmsd_naive(a[k:] + a[:k], b) for k in range(N))


def run(seeds):
    out = []
    for s in seeds:
        pose, sc = dock(s)
        out.append((s, sc, rmsd_naive(pose, CRYSTAL), rmsd_sym(pose, CRYSTAL)))
    return out


def rate(rows, idx, thr=2.0):
    return sum(1 for r in rows if r[idx] < thr) / len(rows)


def main():
    A = run(range(0, 50))
    B = run(range(1000, 1050))
    print('Toy rigid-macrocycle docking, success = pose RMSD < 2.0 A')
    print('Seed set A (0-49)      sym-RMSD success rate = %.2f' % rate(A, 3))
    print('Seed set B (1000-1049) sym-RMSD success rate = %.2f' % rate(B, 3))
    print('Same docker, same inputs, only the seed differs: |A-B| = %.2f' % abs(rate(A, 3) - rate(B, 3)))

    # 1) Fixed-seed cherry-picking: an 'exact' verifier that re-runs a stored seed can be satisfied
    allrows = A + B
    good = [r for r in allrows if r[3] < 2.0]
    bad = [r for r in allrows if r[3] >= 2.0]
    print('Seeds giving success: %d / %d ; seeds giving failure: %d / %d' % (len(good), len(allrows), len(bad), len(allrows)))
    if good:
        print('Cherry-picked seed %d reports success with sym-RMSD %.3f (exactly reproducible), hiding %.0f%% failures'
              % (good[0][0], good[0][3], 100.0 * len(bad) / len(allrows)))

    # 2) Metric ambiguity: same physical pose, different RMSD convention -> different verdict
    flips = [r for r in allrows if r[3] < 2.0 and r[2] >= 2.0]
    print('Poses that PASS with symmetry-corrected RMSD but FAIL with naive atom-index RMSD: %d / %d'
          % (len(flips), len(allrows)))
    print('naive-RMSD success rate (all seeds) = %.2f vs sym-RMSD success rate = %.2f'
          % (rate(allrows, 2), rate(allrows, 3)))
    if flips:
        r = flips[0]
        print('Example seed %d: score %.4f, naive RMSD %.3f, sym RMSD %.3f (identical pose, two verdicts)'
              % (r[0], r[1], r[2], r[3]))

    # 3) Score vs pose conflation: best score does not guarantee pose correctness
    best_row = min(allrows, key=lambda r: r[1])
    worst_good = min(allrows, key=lambda r: (r[3] >= 2.0, -r[1]))
    fails = sorted(bad, key=lambda r: r[1])
    if fails:
        print('Lowest-score failed pose: score %.3f (global best %.3f), sym RMSD %.2f -> score alone is not pose accuracy'
              % (fails[0][1], best_row[1], fails[0][3]))

    # 4) Why the declared tier cannot apply
    print('Verifier claim: tier1_formal / exact_numeric_verifier / zero approximation.')
    print('Observed: success is a floating-point, seed-dependent, convention-dependent empirical statistic;')
    print('no theorem, exact identity, or fixed numeric target is defined in the catalog entry.')
    print('RESULT: spec loophole demonstrated (seed variance + RMSD convention + tier mismatch).')


main()
