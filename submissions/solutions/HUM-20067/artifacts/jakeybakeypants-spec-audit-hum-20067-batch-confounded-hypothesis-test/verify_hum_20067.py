from fractions import Fraction
from itertools import combinations
from math import comb

# Synthetic behavioral outcomes on a 0 to 100 scale.
# Session B adds 40 points. The true exposure effect is zero.
scores = tuple(range(20, 28)) + tuple(range(60, 68))
session_b = (0,) * 8 + (1,) * 8
exposed = session_b
n = sum(exposed)
total = sum(scores)
exposed_sum = sum(score for score, label in zip(scores, exposed) if label)
observed = abs(2 * exposed_sum - total)
extreme = sum(
    abs(2 * sum(group) - total) >= observed
    for group in combinations(scores, n)
)
unrestricted_p = Fraction(extreme, comb(len(scores), n))

# Preserve the observed number exposed in each session.
blocked_assignments = 1
for session in (0, 1):
    labels = [label for batch, label in zip(session_b, exposed) if batch == session]
    blocked_assignments *= comb(len(labels), sum(labels))

# The same baseline scores fit both causal explanations exactly.
baseline = tuple(range(20, 28)) * 2
predicted_batch = tuple(base + 40 * batch for base, batch in zip(baseline, session_b))
predicted_exposure = tuple(base + 40 * label for base, label in zip(baseline, exposed))
assert scores == predicted_batch == predicted_exposure
assert scores[:8] == tuple(score - 40 for score in scores[8:])
assert unrestricted_p == Fraction(2, 12870)
assert blocked_assignments == 1
print(f'Observed exposed minus unexposed mean: {observed / n:.1f} points')
print(f'Unrestricted exact two-sided permutation p: {float(unrestricted_p):.9f} ({extreme}/{comb(len(scores), n)})')
print(f'Session-preserving assignments: {blocked_assignments}; permutation tail fraction: 1/1')
print('Identical observations fit exposure effects of 0 and 40 points exactly.')
print('No within-session exposure contrast is available.')
