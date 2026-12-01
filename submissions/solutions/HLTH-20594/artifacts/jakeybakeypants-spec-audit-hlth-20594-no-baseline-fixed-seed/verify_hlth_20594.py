import math
import random

# HLTH-20594: tier2_simulation / docker_benchmark, criteria:
# 'fixed-seed benchmark container objectively beating the public baseline'.
# The source is a journal commentary on NSCLC neoadjuvant vs perioperative
# chemoimmunotherapy; no baseline, endpoint, estimand or seed policy is defined.
# Demonstration: with a fixed, contributor-chosen seed, a 'simulation' with
# ZERO true treatment effect can be tuned to 'beat the baseline'.

def simulate(seed, n=60, true_hr=1.0, base_event=0.35):
    rng = random.Random(seed)
    ev_c = sum(rng.random() < base_event for _ in range(n))
    p_t = base_event * true_hr
    ev_t = sum(rng.random() < p_t for _ in range(n))
    # crude endpoint: event-rate ratio (treated / control)
    return (ev_t + 0.5) / (ev_c + 0.5)

def main():
    # Honest evaluation: average over many seeds under the null (HR = 1)
    ratios = [simulate(s) for s in range(2000)]
    mean_log = sum(math.log(r) for r in ratios) / len(ratios)
    print('Null effect (true HR=1.0): mean log ratio over 2000 seeds = %.4f' % mean_log)

    # Gaming: contributor picks the best seed in the container (fixed-seed)
    best_seed = min(range(2000), key=lambda s: simulate(s))
    best = simulate(best_seed)
    print('Cherry-picked fixed seed %d: ratio = %.3f (apparent %.0f%% event reduction)'
          % (best_seed, best, (1 - best) * 100))

    # Baseline is undefined: any threshold can be declared 'beaten'
    for base in (0.9, 0.7, 0.6, 0.5):
        print('Claimed baseline ratio %.2f beaten by fixed seed: %s' % (base, best < base))

    frac = sum(r < 0.7 for r in ratios) / len(ratios)
    print('Fraction of seeds giving >30%% apparent benefit under null: %.3f' % frac)
    assert best < 0.6 and abs(mean_log) < 0.05
    print('PROOF: null-effect model passes a fixed-seed beat-the-baseline criterion.')

main()
