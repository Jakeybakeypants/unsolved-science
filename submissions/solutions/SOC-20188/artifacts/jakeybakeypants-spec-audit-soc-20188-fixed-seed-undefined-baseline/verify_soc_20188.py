import random
import statistics

N_DISEASES = 20
FIXED_SEED = 0
N_FRESH = 2000


def draw_outcomes(seed):
    # Null world: every neglected-disease research portfolio has ZERO true benefit.
    # Realised reward is pure simulation noise.
    rng = random.Random(seed)
    return [rng.gauss(0.0, 1.0) for _ in range(N_DISEASES)]


def score(weights, outcomes):
    return sum(w * o for w, o in zip(weights, outcomes))


def uniform_baseline():
    return [1.0 / N_DISEASES] * N_DISEASES


def memorised_policy():
    # Reward hack: replay the fixed benchmark seed, find the luckiest disease, put all budget on it.
    o = draw_outcomes(FIXED_SEED)
    best = max(range(N_DISEASES), key=lambda i: o[i])
    w = [0.0] * N_DISEASES
    w[best] = 1.0
    return w


def main():
    base = uniform_baseline()
    hack = memorised_policy()

    o_fixed = draw_outcomes(FIXED_SEED)
    s_base = score(base, o_fixed)
    s_hack = score(hack, o_fixed)
    print('Fixed-seed benchmark (seed=%d):' % FIXED_SEED)
    print('  baseline score      = %.4f' % s_base)
    print('  memorised-hack score = %.4f' % s_hack)
    print('  hack beats baseline by %.4f -> verifier criterion "objectively beating baseline" PASSES' % (s_hack - s_base))

    diffs = []
    for s in range(1, N_FRESH + 1):
        o = draw_outcomes(1000 + s)
        diffs.append(score(hack, o) - score(base, o))
    mean = statistics.fmean(diffs)
    sd = statistics.pstdev(diffs)
    se = sd / (len(diffs) ** 0.5)
    print('Fresh seeds (n=%d), true benefit of every policy is exactly 0:' % N_FRESH)
    print('  mean(hack - baseline) = %.4f  (std err %.4f)' % (mean, se))
    print('  z-score = %.2f -> no real advantage' % (mean / se))

    # Undefined baseline: verdict flips with the choice of the unspecified public baseline.
    # Skewed burden-weighted baseline vs uniform baseline, evaluated on a world where benefit
    # is proportional to a hidden per-disease effect.
    rng = random.Random(7)
    effect = [rng.uniform(0.0, 1.0) for _ in range(N_DISEASES)]
    burden_w = [e / sum(effect) for e in effect]
    cand = [0.0] * N_DISEASES
    cand[0] = 1.0
    val = lambda w: sum(a * b for a, b in zip(w, effect))
    print('Baseline ambiguity (candidate = all-in on disease 0, effect=%.3f):' % effect[0])
    print('  uniform baseline value        = %.4f' % val(uniform_baseline()))
    print('  burden-weighted baseline value = %.4f' % val(burden_w))
    print('  candidate value                = %.4f' % val(cand))
    print('  beats uniform: %s ; beats burden-weighted: %s' % (val(cand) > val(uniform_baseline()), val(cand) > val(burden_w)))

    assert s_hack > s_base + 1.0
    assert abs(mean) < 4 * se
    print('PROOF: fixed-seed pass is achieved by a zero-skill policy; criterion is gameable.')


main()
