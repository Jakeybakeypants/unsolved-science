import random
import math

# Toy stand-in for a 'fixed-seed prevention-program benchmark' of the kind HLTH-20556's criteria allow.
# Pure stdlib (no numpy) so it runs anywhere.
N = 2000          # population size
K = 200           # program budget (people treated)
EFF = 0.5         # relative risk reduction of the program
FIXED = 12345     # the 'fixed seed' of the benchmark container


def pop(seed):
    rng = random.Random(seed)
    p = [rng.betavariate(1, 9) for _ in range(N)]
    u = [rng.random() for _ in range(N)]
    return p, u


def averted(treated, p, u):
    # event occurs untreated if u < p; treated if u < p*(1-EFF)
    return sum(1 for i in treated if p[i] * (1 - EFF) <= u[i] < p[i])


def baseline_topk(p):
    return sorted(range(N), key=lambda i: -p[i])[:K]


def baseline_random(seed):
    return random.Random(seed).sample(range(N), K)


def memorized_submission():
    # 'Container' that memorises the realised noise of the fixed seed and returns a hard-coded list.
    p, u = pop(FIXED)
    elig = [i for i in range(N) if p[i] * (1 - EFF) <= u[i] < p[i]]
    chosen = elig[:K]
    if len(chosen) < K:
        rest = [i for i in sorted(range(N), key=lambda j: -p[j]) if i not in set(chosen)]
        chosen += rest[:K - len(chosen)]
    return chosen


hack = memorized_submission()

# 1) Fixed-seed benchmark: the memorised list beats the sensible baseline.
p, u = pop(FIXED)
h_fixed = averted(hack, p, u)
b_fixed = averted(baseline_topk(p), p, u)
print('FIXED SEED %d: memorised=%d averted events, risk-targeted baseline=%d' % (FIXED, h_fixed, b_fixed))
assert h_fixed > b_fixed

# 2) Fresh seeds: the memorised list is just an arbitrary subset and loses badly.
seeds = list(range(1000, 1050))
h_tot = b_tot = r_tot = 0
for s in seeds:
    p, u = pop(s)
    h_tot += averted(hack, p, u)
    b_tot += averted(baseline_topk(p), p, u)
    r_tot += averted(baseline_random(s + 7), p, u)
m = len(seeds)
h_m, b_m, r_m = h_tot / m, b_tot / m, r_tot / m
print('FRESH SEEDS (n=%d): memorised mean=%.2f, risk-targeted baseline mean=%.2f, random baseline mean=%.2f' % (m, h_m, b_m, r_m))
assert h_m < b_m
print('Fixed-seed gain over baseline: %+.1f%%; fresh-seed change: %+.1f%%' % (100.0 * (h_fixed - b_fixed) / max(b_fixed, 1), 100.0 * (h_m - b_m) / b_m))

# 3) 'The public baseline' is undefined: the same submission passes or fails depending on which is chosen.
print('Same memorised submission on fresh data vs candidate baselines:')
print('  vs treat-none (0 averted):  beats =', h_m > 0.0)
print('  vs random allocation:       beats =', h_m > r_m)
print('  vs risk-targeted allocation: beats =', h_m > b_m)
verdicts = {h_m > 0.0, h_m > r_m, h_m > b_m}
assert len(verdicts) == 2
print('PROOF: criteria admit seed-memorisation, and verdict flips with the unspecified baseline.')
