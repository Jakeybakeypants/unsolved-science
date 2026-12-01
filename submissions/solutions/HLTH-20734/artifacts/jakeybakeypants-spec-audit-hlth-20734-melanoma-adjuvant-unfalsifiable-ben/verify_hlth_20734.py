import math
import random

# HLTH-20734 criteria: 'fixed-seed benchmark container objectively beating the public baseline'.
# No baseline, no simulation model, no metric, no endpoint (RFS/OS), no threshold, no seed is specified.
# Demonstration: a degenerate 'simulator' that ignores melanoma biology and a fixed-seed search
# that reports a 'win' over an arbitrary baseline.

SEED = 12345

def toy_simulator(effect, seed, n=200):
    # Simulated recurrence-free survival rate for a 'therapy' with arbitrary effect parameter.
    rng = random.Random(seed)
    events = 0
    for _ in range(n):
        p = 0.5 * math.exp(-effect)
        events += rng.random() < p
    return 1 - events / n

def public_baseline(seed):
    return toy_simulator(0.0, seed)

# Attack 1: unbounded parameter: an effect parameter is never constrained by clinical evidence.
base = public_baseline(SEED)
huge = toy_simulator(50.0, SEED)
print('baseline RFS (fixed seed):', base)
print('claimed RFS with effect=50 (unphysical):', huge)
print('beats baseline:', huge > base)

# Attack 2: fixed-seed overfitting: pick the best of many arbitrary 'therapies' on the single seed,
# then show that the win does not replicate on fresh seeds with a null (zero-effect) therapy.
best_seed_gain = -1
best_k = None
for k in range(2000):
    # null therapy: effect 0 but different RNG stream salt per candidate
    cand = toy_simulator(0.0, SEED * 1000 + k)
    gain = cand - base
    if gain > best_seed_gain:
        best_seed_gain = gain
        best_k = k
print('best null-candidate gain over fixed-seed baseline: %.4f (candidate %d)' % (best_seed_gain, best_k))

# Replication on fresh seeds: true effect is zero.
gains = []
for s in range(1, 301):
    gains.append(toy_simulator(0.0, s * 7919 + 1) - toy_simulator(0.0, s * 104729 + 3))
mean_gain = sum(gains) / len(gains)
print('mean gain of null therapy across fresh seeds: %.5f' % mean_gain)
print('PROOF: null therapy appears to beat baseline by %.4f on the fixed seed while true gain ~ %.4f' % (best_seed_gain, mean_gain))
assert best_seed_gain > 0.03 and abs(mean_gain) < 0.01
print('OK: spec admits unfalsifiable fixed-seed wins and unphysical parameters')
