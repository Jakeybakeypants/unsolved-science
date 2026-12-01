import math
import random

# Toy multi-host (cattle + badger) stochastic SI model with test-and-cull in cattle.
# Stdlib only. It illustrates two gaps in HLTH-20473's verification block:
#  (1) 'fixed-seed benchmark ... beating the public baseline' defines no model, seed,
#      metric, replicate count or significance rule, and compute runs on the contributor's machine.
#  (2) The objective is unspecified, so degenerate policies score perfectly.

NC, NB, T = 50, 30, 60
BCC, BBC, BCB, BBB = 0.15, 0.10, 0.05, 0.12
CULL = 0.08


def simulate(seed, null_policy=False, cull_all=False):
    rng = random.Random(seed)
    ic, nc = 1, NC
    ib = 2
    if cull_all:
        ic, nc = 0, 0
    total = 0
    for _ in range(T):
        if null_policy:
            # 'intervention' with ZERO epidemiological effect; it only consumes one RNG draw per step
            rng.random()
        pc = 1 - math.exp(-(BCC * ic / NC + BBC * ib / NB))
        pb = 1 - math.exp(-(BCB * ic / NC + BBB * ib / NB))
        new_c = sum(1 for _ in range(nc - ic) if rng.random() < pc)
        new_b = sum(1 for _ in range(NB - ib) if rng.random() < pb)
        removed = sum(1 for _ in range(ic) if rng.random() < CULL)
        ic = ic + new_c - removed
        ib = ib + new_b
        total += ic
    return total  # cumulative infected-cattle-steps (one plausible metric)


def main():
    seeds = range(200)
    base = [simulate(s) for s in seeds]
    null = [simulate(s, null_policy=True) for s in seeds]
    wins = []
    for s, b, n in zip(seeds, base, null):
        if b > 0 and (b - n) / b >= 0.15:
            wins.append((s, (b - n) / b))
    mean_b = sum(base) / len(base)
    mean_n = sum(null) / len(null)
    print('Baseline mean metric (200 seeds):', round(mean_b, 2))
    print('Zero-effect policy mean metric  :', round(mean_n, 2))
    print('Mean relative difference        : %.3f' % ((mean_b - mean_n) / mean_b))
    print('Seeds where the ZERO-EFFECT policy beats baseline by >=15%%: %d / 200' % len(wins))
    assert wins, 'expected at least one cherry-pickable seed'
    best = max(wins, key=lambda w: w[1])
    print('Best cherry-picked seed %d: apparent improvement %.1f%% from a policy that does nothing' % (best[0], 100 * best[1]))
    assert abs(mean_b - mean_n) / mean_b < 0.1
    assert len(wins) >= 5

    # Degenerate objective: remove all cattle at t=0. The metric is 0 in every seed, a 100% 'improvement',
    # while the badger reservoir (the open multi-host question) is untouched.
    cull = [simulate(s, cull_all=True) for s in range(50)]
    print('Cull-all-cattle metric (50 seeds): max =', max(cull), ' vs baseline mean', round(mean_b, 2))
    assert max(cull) == 0 and mean_b > 0
    print('PROOF: unspecified baseline/seed/metric lets a null policy and a degenerate policy both beat the baseline.')


main()
