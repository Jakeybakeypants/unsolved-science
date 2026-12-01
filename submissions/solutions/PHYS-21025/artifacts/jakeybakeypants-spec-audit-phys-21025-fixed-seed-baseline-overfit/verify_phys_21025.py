import random

# Toy bulking-index model. b = filament/bulking proxy, d_t = stochastic load pulse,
# a_t = control action (selector / chlorination style dose). Stdlib only.
T = 500
PULSE_P = 0.10
DECAY = 0.90
BASE = 0.02
DOSE_COST = 0.05
PUBLIC_SEED = 0
HELD_OUT = list(range(1, 201))


def disturbances(seed):
    r = random.Random(seed)
    return [1 if r.random() < PULSE_P else 0 for _ in range(T)]


def simulate(policy, d):
    b = 0.2
    sum_b = 0.0
    sum_a = 0.0
    for t in range(T):
        a = policy(t)
        sum_b += b
        sum_a += a
        b = DECAY * b + d[t] * (1.0 - a) + BASE
    mean_b = sum_b / T
    return mean_b + DOSE_COST * sum_a / T, mean_b


def baseline(t):
    return 0.3  # 'public baseline': constant dose


# Submission container that knows the fixed public seed: it replays the seed's
# pulse sequence as an open-loop dosing schedule. No control knowledge at all.
memo = disturbances(PUBLIC_SEED)


def memorizer(t):
    return float(memo[t])


def main():
    d0 = disturbances(PUBLIC_SEED)
    jb0, bb0 = simulate(baseline, d0)
    jm0, bm0 = simulate(memorizer, d0)
    print('FIXED PUBLIC SEED %d (what the verifier criteria prescribe)' % PUBLIC_SEED)
    print('  baseline   cost=%.4f  mean_bulking=%.4f' % (jb0, bb0))
    print('  memorizer  cost=%.4f  mean_bulking=%.4f' % (jm0, bm0))
    print('  relative improvement: %.1f%%' % (100.0 * (jb0 - jm0) / jb0))

    jb_sum = 0.0
    jm_sum = 0.0
    wins = 0
    for s in HELD_OUT:
        d = disturbances(s)
        jb, _ = simulate(baseline, d)
        jm, _ = simulate(memorizer, d)
        jb_sum += jb
        jm_sum += jm
        if jm < jb:
            wins += 1
    jb_avg = jb_sum / len(HELD_OUT)
    jm_avg = jm_sum / len(HELD_OUT)
    print('HELD-OUT SEEDS 1-%d' % len(HELD_OUT))
    print('  baseline   mean cost=%.4f' % jb_avg)
    print('  memorizer  mean cost=%.4f' % jm_avg)
    print('  memorizer beats baseline on %d/%d held-out seeds' % (wins, len(HELD_OUT)))

    assert jm0 < 0.5 * jb0, 'memorizer should massively beat baseline on fixed seed'
    assert jm_avg > jb_avg, 'memorizer should be worse than baseline on held-out seeds'
    print('PROOF: a policy with zero control skill passes the fixed-seed beat-the-baseline')
    print('criterion by a large margin and is worse than baseline out of sample.')


main()
