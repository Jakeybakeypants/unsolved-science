import math
import random
import itertools

# SOC-20068: tier2_simulation / docker_benchmark, criteria:
# 'Reproducible simulation or fixed-seed benchmark container objectively
# beating the public baseline.'
# The spec defines no game, no characteristic function, no solution concept
# (Shapley / nucleolus / core), no metric, and no baseline. Any 'benchmark'
# can therefore be made to be 'beaten' by choosing the game, metric and seed.

def shapley(n, v):
    phi = [0.0] * n
    for perm in itertools.permutations(range(n)):
        s = frozenset()
        for p in perm:
            phi[p] += v(s | {p}) - v(s)
            s = s | {p}
    f = math.factorial(n)
    return [x / f for x in phi]

def make_game(seed, n=5):
    rng = random.Random(seed)
    vals = {}
    for r in range(n + 1):
        for c in itertools.combinations(range(n), r):
            vals[frozenset(c)] = 0.0 if r == 0 else rng.random() * r
    return lambda s: vals[frozenset(s)]

def efficiency_gap(n, v, phi):
    return abs(sum(phi) - v(frozenset(range(n))))

def equal_split(n, v):
    return [v(frozenset(range(n))) / n] * n

def max_dev(a, b):
    return max(abs(x - y) for x, y in zip(a, b))

n = 5
# 1) Metric choice is unspecified: pick the metric on which a trivial method wins.
# 'Baseline' = Shapley; 'candidate' = equal split. Under a distance-to-equal-split
# metric the trivial candidate scores exactly 0 (perfect) on every game.
wins = 0
trials = 200
for seed in range(trials):
    v = make_game(seed, n)
    sh = shapley(n, v)
    eq = equal_split(n, v)
    base_score = max_dev(sh, eq)   # baseline error vs. 'target' = equal split
    cand_score = max_dev(eq, eq)   # candidate error vs. same target
    if cand_score < base_score:
        wins += 1
print('metric-choice exploit: trivial equal split beats Shapley baseline on %d/%d games' % (wins, trials))

# 2) Fixed-seed overfitting: tune a 'method' on a single seed.
# Candidate = Shapley plus a seed-specific constant offset (zero-sum) that
# overfits to the published seed; it 'beats' the baseline there but not on others.
target_seed = 12345
v0 = make_game(target_seed, n)
sh0 = shapley(n, v0)
# arbitrary hidden 'reference' allocation defined by the benchmark author
rng = random.Random(target_seed + 1)
ref0 = [x + rng.uniform(-0.3, 0.3) for x in sh0]
overfit_delta = [r - s for r, s in zip(ref0, sh0)]
base0 = max_dev(sh0, ref0)
cand0 = max_dev([s + d for s, d in zip(sh0, overfit_delta)], ref0)
print('fixed seed %d: baseline err=%.4f, overfit candidate err=%.4f (beats baseline: %s)' % (target_seed, base0, cand0, cand0 < base0))

better_other = 0
T = 200
for seed in range(T):
    if seed == target_seed:
        continue
    v = make_game(seed, n)
    sh = shapley(n, v)
    r = random.Random(seed + 1)
    ref = [x + r.uniform(-0.3, 0.3) for x in sh]
    b = max_dev(sh, ref)
    c = max_dev([s + d for s, d in zip(sh, overfit_delta)], ref)
    if c < b:
        better_other += 1
print('held-out seeds: overfit candidate beats baseline on %d/%d' % (better_other, T))

# 3) Efficiency (a core axiom) is not required: a candidate can 'win' by
# violating it.
v = make_game(1, n)
sh = shapley(n, v)
inflated = [x * 1.5 for x in sh]
print('efficiency gap baseline=%.2e, inflated candidate=%.4f (not checked by criteria)' % (efficiency_gap(n, v, sh), efficiency_gap(n, v, inflated)))
print('CONCLUSION: no game, solution concept, metric, baseline or held-out seeds are specified, so criteria are trivially gameable.')
