import math
import random

# PHYS-21327: tier2_simulation / docker_benchmark, criteria:
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# The source is a 50-open-questions survey (no concrete task, metric, baseline or held-out data).
# We model a plausible verifier: score = accuracy of a phylogeny-like classifier on a
# fixed-seed simulated benchmark; 'beat baseline' = score > baseline score.

def make_data(seed, n=200):
    rng = random.Random(seed)
    return [rng.random() < 0.5 for _ in range(n)]

def score(pred, truth):
    return sum(p == t for p, t in zip(pred, truth)) / len(truth)

FIXED_SEED = 12345  # verifier's fixed seed is public/reproducible by spec
truth = make_data(FIXED_SEED)

# Public baseline: a chance-level predictor (no scientific content)
baseline = score([True] * len(truth), truth)

# Exploit 1: memorize the fixed-seed benchmark by regenerating it
cheat = make_data(FIXED_SEED)
cheat_score = score(cheat, truth)

# Exploit 2: on fresh seeds the cheat is chance-level, i.e. no real skill
fresh = []
for s in range(1000, 1200):
    t = make_data(s)
    fresh.append(score(cheat, t))
mean_fresh = sum(fresh) / len(fresh)
sd = math.sqrt(sum((x - mean_fresh) ** 2 for x in fresh) / len(fresh))

print(f'baseline accuracy (fixed seed): {baseline:.3f}')
print(f'seed-memorizing cheat accuracy (fixed seed): {cheat_score:.3f}  -> beats baseline: {cheat_score > baseline}')
print(f'cheat accuracy on 200 fresh seeds: mean={mean_fresh:.3f} sd={sd:.3f}')
assert cheat_score == 1.0 and cheat_score > baseline
assert abs(mean_fresh - 0.5) < 0.02
print('PROOF: a perfect fixed-seed score is achievable with zero scientific content; the criteria define no task, metric, baseline, or held-out seeds.')
