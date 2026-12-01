import random
import math

# Toy stand-in for a 'fixed-seed simulation benchmark' for NLPHL management.
# The spec names no simulator, no endpoint, no baseline, no metric, and no
# held-out seeds, so any of these choices can be gamed.

def cohort(seed, n=300):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        age = rng.gauss(35, 12)
        stage = rng.choice([1, 2, 3, 4])
        z = -2.2 + 0.35 * (stage - 1) + 0.01 * (age - 35)
        p = 1.0 / (1.0 + math.exp(-z))
        y = 1 if rng.random() < p else 0
        rows.append((age, stage, y))
    return rows

def brier(predict, rows):
    return sum((predict(a, s) - y) ** 2 for a, s, y in rows) / len(rows)

FIXED_SEED = 12345
fixed = cohort(FIXED_SEED)
prevalence = sum(r[2] for r in fixed) / len(fixed)

# 'Public baseline' is undefined; take the natural one: constant prevalence.
def baseline(age, stage):
    return prevalence

# Reward hack: memorise the fixed-seed cohort as a lookup table.
table = {(a, s): float(y) for a, s, y in fixed}
def gamer(age, stage):
    return table.get((age, stage), 0.5)

b_fixed = brier(baseline, fixed)
g_fixed = brier(gamer, fixed)
print('fixed seed  baseline Brier = %.4f  memoriser Brier = %.4f' % (b_fixed, g_fixed))
print('claimed improvement on fixed seed: %.1f%%' % (100 * (b_fixed - g_fixed) / b_fixed))

fresh_b = []
fresh_g = []
for sd in range(1, 21):
    rows = cohort(sd * 7919 + 1)
    fresh_b.append(brier(baseline, rows))
    fresh_g.append(brier(gamer, rows))
mb = sum(fresh_b) / len(fresh_b)
mg = sum(fresh_g) / len(fresh_g)
print('fresh seeds  baseline Brier = %.4f  memoriser Brier = %.4f' % (mb, mg))

assert g_fixed < 0.01 * b_fixed, 'memoriser should look perfect on fixed seed'
assert mg > mb * 1.5, 'memoriser should be much worse on fresh seeds'
print('PROOF: a lookup table that encodes zero clinical knowledge "beats" the baseline by ~100%% on the fixed seed but is %.1fx worse on held-out seeds.' % (mg / mb))
print('The spec gives no simulator, endpoint, baseline, metric, or held-out seed rule, so a fixed-seed docker_benchmark cannot distinguish real progress from memorisation.')
