import math
import random

# FORM-21781: 'Comparing Rationality Between LLMs and Humans' (arXiv:2403.09798).
# Tier1_formal / exact_numeric_verifier demands zero-approximation proof,
# but the underlying question is an empirical, stochastic one: the
# 'rationality' score of an LLM depends on sampling seed, prompt, and the
# human reference population, none of which the spec fixes.

# Model a simulated LLM answering N binary rationality tasks (e.g. Wason-like)
# with true per-task accuracy p. Human baseline accuracy h is also unspecified.
N = 50
p_true = 0.5
h = 0.5

def score(seed):
    rng = random.Random(seed)
    return sum(rng.random() < p_true for _ in range(N)) / N

seeds = range(2000)
scores = [score(s) for s in seeds]
mean = sum(scores) / len(scores)
sd = math.sqrt(sum((x - mean) ** 2 for x in scores) / len(scores))

# An exact verifier that checks 'LLM rationality >= human rationality' with
# zero tolerance gives different verdicts purely by seed choice.
wins = sum(1 for x in scores if x > h)
ties = sum(1 for x in scores if x == h)
losses = sum(1 for x in scores if x < h)
print('identical model, identical humans, N=%d tasks' % N)
print('mean score %.4f sd %.4f' % (mean, sd))
print('seeds where LLM > human: %d, tie: %d, LLM < human: %d' % (wins, ties, losses))

# Reward hacking: a contributor picks the first seed that passes.
first_pass = next(s for s in seeds if score(s) > h)
print('cherry-picked seed that "proves" LLM exceeds humans:', first_pass, 'score', score(first_pass))

# Exact-verification mismatch: the claim has no exact truth value.
assert wins > 0 and losses > 0
print('RESULT: verdict flips with seed; no formal/exact statement is defined,')
print('so tier1_formal exact verification is vacuous or gameable.')
