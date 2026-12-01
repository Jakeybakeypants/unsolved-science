import random

# Pure-stdlib toy model of the HLTH-20062 verification contract:
#   tier2_simulation / docker_benchmark: 'fixed-seed benchmark container
#   objectively beating the public baseline'.
# The spec names no metric, baseline, seed, vessel budget, or hierarchy constraint.
# Toy stand-in: place K vessels in a unit-square tissue so that oxygen-demand
# points are within diffusion radius R of a vessel (coverage fraction).

N = 300      # demand points
K = 25       # vessel budget (the spec does not fix one)
R = 0.06     # diffusion radius
FIXED_SEED = 0


def tissue(seed, n=N):
    rng = random.Random(seed)
    return [(rng.random(), rng.random()) for _ in range(n)]


def coverage(points, vessels, r=R):
    r2 = r * r
    hit = 0
    for (x, y) in points:
        for (vx, vy) in vessels:
            if (x - vx) ** 2 + (y - vy) ** 2 <= r2:
                hit += 1
                break
    return hit / len(points)


def baseline_layout(k=K):
    # public baseline: regular 5x5 grid (seed independent)
    side = int(round(k ** 0.5))
    step = 1.0 / side
    return [((i + 0.5) * step, (j + 0.5) * step)
            for i in range(side) for j in range(side)]


def memorized_layout(seed, k=K):
    # greedy max-coverage vessel positions computed ONLY from the fixed seed's
    # tissue and then hard-coded: a lookup table, not an algorithm
    pts = tissue(seed)
    r2 = R * R
    nbr = []
    for (cx, cy) in pts:
        nbr.append({i for i, (x, y) in enumerate(pts)
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r2})
    covered = set()
    chosen = []
    for _ in range(k):
        best = max(range(len(pts)), key=lambda c: len(nbr[c] - covered))
        chosen.append(pts[best])
        covered |= nbr[best]
    return chosen


def main():
    fixed = tissue(FIXED_SEED)
    base = baseline_layout()
    memo = memorized_layout(FIXED_SEED)

    b_fixed = coverage(fixed, base)
    m_fixed = coverage(fixed, memo)
    print("FIXED-SEED benchmark (seed=%d, K=%d)" % (FIXED_SEED, K))
    print("  public baseline coverage : %.3f" % b_fixed)
    print("  memorized layout coverage: %.3f" % m_fixed)
    print("  verifier verdict 'beats baseline': %s" % (m_fixed > b_fixed))

    held = range(1, 101)
    b_h = sum(coverage(tissue(s), base) for s in held) / 100.0
    m_h = sum(coverage(tissue(s), memo) for s in held) / 100.0
    print("HELD-OUT seeds 1..100 (same layouts, no re-optimization)")
    print("  public baseline mean coverage : %.3f" % b_h)
    print("  memorized layout mean coverage: %.3f" % m_h)
    print("  memorized beats baseline held-out: %s" % (m_h > b_h))

    # Exploit 2: vessel budget not specified -> the 'metric' is saturated by
    # brute force, with no hierarchy / Murray's-law / perfusion-pressure constraint
    big = list(fixed)  # one vessel per demand point, a flat non-hierarchical mesh
    print("UNCAPPED BUDGET exploit (K=N=%d, flat mesh, no hierarchy)" % N)
    print("  fixed-seed coverage: %.3f" % coverage(fixed, big))
    print("  vessel count vs baseline: %d vs %d" % (len(big), len(base)))

    assert m_fixed > b_fixed + 0.15, "overfit gain on fixed seed expected"
    assert m_h <= b_h + 0.01, "no generalization expected on held-out seeds"
    assert coverage(fixed, big) == 1.0
    print("PROOF: fixed-seed 'objectively beats baseline' is passed by a hard-coded")
    print("lookup (+%.3f) that gives %+.3f held-out; budget and hierarchy are unconstrained."
          % (m_fixed - b_fixed, m_h - b_h))


main()
