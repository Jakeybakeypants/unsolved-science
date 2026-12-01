import random
import math
from fractions import Fraction

# FORM-21800: tier1_formal / exact_numeric_verifier / 'zero approximation'
# paired with a stochastic, floating-point, fault-tolerant gossip all-reduce problem.
# Stdlib only.


def pairwise_gossip_exact(n, rounds, rng):
    v = [Fraction(i * i + 1) for i in range(n)]
    mean = sum(v) / n
    for _ in range(rounds):
        i = rng.randrange(n)
        j = rng.randrange(n - 1)
        if j >= i:
            j += 1
        a = (v[i] + v[j]) / 2
        v[i] = a
        v[j] = a
    return max(abs(x - mean) for x in v)


print('=== Exp 1: exact (Fraction) randomized gossip never reaches exact consensus ===')
n = 16
rng = random.Random(1)
for R in (50, 100, 200):
    e = pairwise_gossip_exact(n, R, rng)
    print('rounds=%d  max |x_i - mean| = %.3e  (exactly zero? %s)' % (R, float(e), e == 0))
zeros = 0
trials = 200
for t in range(trials):
    r = random.Random(1000 + t)
    if pairwise_gossip_exact(n, 100, r) == 0:
        zeros += 1
print('exact-zero-error runs after 100 rounds: %d / %d' % (zeros, trials))
assert zeros == 0
print('=> a zero-approximation check can only be met by a non-gossip (centralized or')
print('   deterministic) all-reduce, or else needs an undeclared tolerance. Spec gives neither.')

print()
print('=== Exp 2: float all-reduce result depends on reduction order ===')
vals = [1e16, 1.0, -1e16, 0.1, 0.2, 0.3, 1e-3, 7.0, -7.0, 0.7]
exact = sum(Fraction(x) for x in vals)
rng = random.Random(7)
sums = set()
for _ in range(2000):
    p = vals[:]
    rng.shuffle(p)
    s = 0.0
    for x in p:
        s += x
    sums.add(s)
print('distinct float sums over 2000 orderings of the same 10 inputs: %d' % len(sums))
print('exact rational sum (as float): %r' % float(exact))
print('float sums range: %r .. %r' % (min(sums), max(sums)))
assert len(sums) > 1
print('=> "exact numeric" is undefined for floating-point reductions (topology/schedule changes the bits).')
print('   The spec fixes no number system, order, or reference value.')

print()
print('=== Exp 3: ambiguous target under faults: push-sum with message loss ===')


def push_sum_lossy(n, rounds, p_loss, rng):
    s = [float(i) for i in range(n)]
    w = [1.0] * n
    for _ in range(rounds):
        ns = [x / 2 for x in s]
        nw = [x / 2 for x in w]
        for i in range(n):
            j = rng.randrange(n - 1)
            if j >= i:
                j += 1
            if rng.random() >= p_loss:
                ns[j] += s[i] / 2
                nw[j] += w[i] / 2
        s, w = ns, nw
    return [s[i] / w[i] for i in range(n)]


true_mean = sum(range(16)) / 16
biases = []
spreads = []
for seed in range(20):
    est = push_sum_lossy(16, 60, 0.1, random.Random(seed))
    biases.append(max(abs(x - true_mean) for x in est))
    spreads.append(max(est) - min(est))
print('true mean of initial values: %.4f' % true_mean)
print('max node error vs true mean over 20 seeds: %.4f (median %.4f)' % (max(biases), sorted(biases)[10]))
print('max inter-node spread: %.3e' % max(spreads))
assert max(biases) > 1e-3

# a trivial centralized 'resilient' all-reduce that trivially passes an exact check
surv = [Fraction(i) for i in range(16) if i != 3]
print('centralized exact reduce over survivors (node 3 crashed): %s' % (sum(surv) / len(surv)))
print('centralized exact reduce over all inputs:                 %s' % (Fraction(sum(range(16)), 16)))
print('=> two different "exact" answers; the spec does not say which observable is required,')
print('   and a trivial Fraction sum passes the verifier while having none of the gossip/resilience content.')
print()
print('VERDICT: exact_numeric_verifier + tier1_formal mismatches a stochastic, asymptotic, fault-tolerant')
print('floating-point gossip problem; no concrete claim, parameters, fault model, or tolerance is specified.')
