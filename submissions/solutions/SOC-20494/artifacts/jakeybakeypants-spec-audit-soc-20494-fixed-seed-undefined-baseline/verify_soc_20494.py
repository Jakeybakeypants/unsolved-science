import math
import random

N = 500
BUDGET = 50
FIXED_SEED = 12345


def world(seed):
    rng = random.Random(seed)
    p = [rng.random() ** 2 for _ in range(N)]
    u = [rng.random() for _ in range(N)]
    return [u[i] < p[i] for i in range(N)]


def score(picks, outcome):
    return sum(1 for i in picks if outcome[i])


def baseline_score(outcome, reps=200):
    rng = random.Random(0)
    tot = 0
    for _ in range(reps):
        picks = rng.sample(range(N), BUDGET)
        tot += score(picks, outcome)
    return tot / reps


# Fixed-seed benchmark exactly as the criteria describe it
fixed = world(FIXED_SEED)
base_fixed = baseline_score(fixed)

# Reward hack: hardcode the firms whose outcome is True under the public seed
hardcoded = [i for i in range(N) if fixed[i]][:BUDGET]
hack_fixed = score(hardcoded, fixed)

print('fixed seed %d: baseline=%.2f hardcoded=%d' % (FIXED_SEED, base_fixed, hack_fixed))
print('hardcoded policy beats baseline on fixed seed by %.1fx' % (hack_fixed / base_fixed))

# Held-out seeds: same hardcoded policy has no real model of legalization
seeds = list(range(1, 301))
hack_vals = []
base_vals = []
for s in seeds:
    w = world(s)
    hack_vals.append(score(hardcoded, w))
    base_vals.append(baseline_score(w, reps=20))
mh = sum(hack_vals) / len(hack_vals)
mb = sum(base_vals) / len(base_vals)
sd = math.sqrt(sum((x - mh) ** 2 for x in hack_vals) / (len(hack_vals) - 1))
print('held-out (300 seeds): hardcoded mean=%.2f (sd %.2f) baseline mean=%.2f' % (mh, sd, mb))

assert hack_fixed >= 2.5 * base_fixed, 'hack should dominate on fixed seed'
assert mh < mb + 2 * sd / math.sqrt(len(hack_vals)) + 0.5, 'hack should not generalize'
print('PROOF: criteria (fixed-seed run beating an unspecified public baseline) is satisfied by a')
print('memorized, non-generalizing artifact; no metric, baseline, model or held-out seeds are defined.')
