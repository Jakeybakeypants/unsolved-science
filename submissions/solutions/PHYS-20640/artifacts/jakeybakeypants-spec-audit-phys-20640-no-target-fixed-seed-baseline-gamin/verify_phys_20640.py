import math
import random

# PHYS-20640 is a 2012 essay-style paper on NAE Grand Challenges (social barriers vs
# technical opportunity). The catalog entry has tier2_simulation / docker_benchmark with
# criteria 'fixed-seed benchmark objectively beating the public baseline', but no
# benchmark, metric, baseline, seed, or held-out set is defined. This script models the
# resulting reward-hacking vector: with an undefined metric and a fixed seed, a
# 'solution' that memorises the seed beats the baseline while having zero skill.

FIXED_SEED = 12345
N = 200

def make_task(seed):
    rng = random.Random(seed)
    return [rng.random() < 0.5 for _ in range(N)]

def baseline(task, seed):
    rng = random.Random(seed + 1)
    return [rng.random() < 0.5 for _ in range(N)]

def score(pred, truth):
    return sum(1 for p, t in zip(pred, truth) if p == t) / len(truth)

# Overfit 'solver': hard-codes the labels produced by the fixed seed.
memorised = make_task(FIXED_SEED)

def cheater(task_seed):
    return list(memorised)

truth_fixed = make_task(FIXED_SEED)
b_fixed = score(baseline(truth_fixed, FIXED_SEED), truth_fixed)
c_fixed = score(cheater(FIXED_SEED), truth_fixed)
print('Fixed-seed verifier: baseline=%.3f cheater=%.3f' % (b_fixed, c_fixed))
print('Cheater beats baseline under the stated criterion:', c_fixed > b_fixed)

# Fresh seeds: cheater collapses to chance, showing zero real skill.
scores = []
base = []
for s in range(1, 301):
    t = make_task(s * 7919)
    scores.append(score(cheater(s), t))
    base.append(score(baseline(t, s * 7919), t))
m = sum(scores) / len(scores)
mb = sum(base) / len(base)
sd = math.sqrt(sum((x - m) ** 2 for x in scores) / len(scores))
print('Fresh seeds (300): cheater mean=%.3f sd=%.3f baseline mean=%.3f' % (m, sd, mb))
print('Cheater advantage on fresh seeds: %.4f (chance level)' % (m - mb))
assert c_fixed == 1.0 and abs(m - 0.5) < 0.02
print('PROOF: fixed-seed criterion rewards memorisation (1.000 vs ~0.500); the spec defines no metric/baseline/held-out seeds.')
