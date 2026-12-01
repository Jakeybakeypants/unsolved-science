import json
import math
from fractions import Fraction

# FORM-21123 spec: statement is a generic catalog template with no concrete
# mathematical claim. Criteria: 'Formal proof (Lean 4 / Coq) or exact
# algebraic/numeric verification with zero approximation'.
# The source is an applied robotics RL paper (JRSJ 2018), which has no
# exact-arithmetic target. We show that any exact verifier built from the
# spec has no target to check, so a trivially true identity passes.

def exact_numeric_verifier(payload):
    # Faithful model of the spec: accept if exact rational check holds.
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs

# 1. Vacuous submission: tautology unrelated to RL/robotics passes.
trivial = {'lhs': '1/3', 'rhs': '2/6'}
print('trivial tautology accepted:', exact_numeric_verifier(trivial))

# 2. Any policy-return claim is empirical (stochastic), so exact equality
# cannot be demanded of it; float approximation is exactly what the spec bans.
import random
def rollout_return(seed, n=1000):
    r = random.Random(seed)
    return sum(r.gauss(0.5, 1.0) for _ in range(n)) / n

vals = [rollout_return(s) for s in range(5)]
print('mean returns over 5 seeds:', [round(v, 4) for v in vals])
spread = max(vals) - min(vals)
print('spread across seeds:', round(spread, 4))
print('exact equality across seeds possible:', len(set(vals)) == 1)

# 3. Fixed-seed overfitting: choosing the best seed inflates the claim.
best = max(rollout_return(s) for s in range(200))
true_mean = 0.5
print('best-of-200 seed return:', round(best, 4), 'vs true mean', true_mean)
print('inflation from seed selection:', round(best - true_mean, 4))

assert exact_numeric_verifier(trivial)
assert spread > 0
print('RESULT: exact tier cannot meaningfully verify an RL-control claim; vacuous tautology passes and seed-picking inflates empirical returns.')
