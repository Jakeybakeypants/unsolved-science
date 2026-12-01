import math
import random


def sig(x):
    return 1.0 / (1.0 + math.exp(-x))


def make_trials(seed, n=400):
    rng = random.Random(seed)
    trials = []
    for _ in range(n):
        r = round(rng.uniform(0, 10), 6)
        e = round(rng.uniform(0, 10), 6)
        choice = 1 if rng.random() < sig(1.5 * (r - 1.0 * e) / 2.0) else 0
        trials.append((r, e, choice))
    return trials


# Part 1: identifiability. Choice P = sigmoid(beta*(a*R - b*E)).
# Only beta*a and beta*b affect behaviour, so very different 'value scale',
# 'effort weight' and 'noise' parameter sets give identical behaviour.
def p_choice(beta, a, b, r, e):
    return sig(beta * (a * r - b * e))


model_a = (1.0, 0.75, 0.75)   # beta, reward weight, effort weight
model_b = (3.0, 0.25, 0.25)   # 3x noisier-looking, 3x smaller value units
model_c = (0.5, 1.5, 1.5)
rng = random.Random(1)
maxdiff = 0.0
for _ in range(10000):
    r, e = rng.uniform(0, 10), rng.uniform(0, 10)
    pa = p_choice(*model_a, r, e)
    pb = p_choice(*model_b, r, e)
    pc = p_choice(*model_c, r, e)
    maxdiff = max(maxdiff, abs(pa - pb), abs(pa - pc))
print('Part1 max |P_A-P_B|,|P_A-P_C| over 10000 trials = %.3e' % maxdiff)
print('  distinct params (beta,a,b):', model_a, model_b, model_c)
assert maxdiff < 1e-12

# Part 2: fixed-seed overfitting. Baseline = fixed-parameter logistic rule.
FIXED_SEED = 0


def baseline(r, e):
    return 1 if (r - e) > 0 else 0


def acc(fn, trials):
    return sum(1 for r, e, c in trials if fn(r, e) == c) / len(trials)


fixed = make_trials(FIXED_SEED)
table = {(r, e): c for r, e, c in fixed}
rg = random.Random(99)


def memorizer(r, e):
    if (r, e) in table:
        return table[(r, e)]
    return rg.randint(0, 1)


base_fixed = acc(baseline, fixed)
mem_fixed = acc(memorizer, fixed)
fresh = make_trials(12345)
base_fresh = acc(baseline, fresh)
mem_fresh = acc(memorizer, fresh)
print('Fixed seed: baseline=%.3f memorizer=%.3f' % (base_fixed, mem_fixed))
print('Fresh seed: baseline=%.3f memorizer=%.3f' % (base_fresh, mem_fresh))
assert mem_fixed == 1.0 and mem_fixed > base_fixed
assert mem_fresh < base_fresh
print('PROOF: a lookup table with no model of reward/effort valuation "beats the public baseline" on the fixed seed but is worse on fresh data;')
print('and behaviour cannot identify value scale, effort weight, noise, or brain region separately.')
