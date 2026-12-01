import random
import statistics

# Toy model of the PHYS-21294 verification contract:
#   tier2_simulation / docker_benchmark / 'fixed-seed benchmark container
#   objectively beating the public baseline'.
# The spec defines no simulator, no instance generator, no baseline, no metric,
# no held-out seeds. The source is a qualitative EURAD review of waste routes.
# Stdlib only (no numpy needed).

N_STREAMS = 30
N_ROUTES = 4
FIXED_SEED = 0          # the spec says 'fixed-seed', so the seed is public


def make_instance(seed):
    rng = random.Random(seed)
    cost = [[rng.uniform(1, 10) for _ in range(N_ROUTES)] for _ in range(N_STREAMS)]
    # dose anti-correlated with cost: cheaper routes give more exposure
    dose = [[max(0.0, 6 - 0.5 * c + rng.gauss(0, 0.3)) for c in row] for row in cost]
    return cost, dose


def total(policy, table):
    return sum(table[i][r] for i, r in enumerate(policy))


def baseline_policy(_cost):
    return [0] * N_STREAMS  # 'public baseline': default route for everything


def greedy_policy(cost):
    return [min(range(N_ROUTES), key=lambda r: row[r]) for row in cost for _ in [0]]


# ---- Exploit 1: fixed-seed memorisation -------------------------------------
fc, fd = make_instance(FIXED_SEED)
memorised = greedy_policy(fc)  # hard-coded constants, not a method
b_fixed = total(baseline_policy(fc), fc)
m_fixed = total(memorised, fc)
print("Fixed seed %d: baseline cost=%.2f memorised cost=%.2f -> beats baseline: %s"
      % (FIXED_SEED, b_fixed, m_fixed, m_fixed < b_fixed))

wins = 0
diffs = []
legit_wins = 0
T = 300
for s in range(1000, 1000 + T):
    c, d = make_instance(s)
    b = total(baseline_policy(c), c)
    m = total(memorised, c)
    g = total(greedy_policy(c), c)
    wins += m < b
    legit_wins += g < b
    diffs.append(b - m)
print("Fresh seeds (%d): memorised beats baseline in %.1f%% ; mean advantage=%.3f"
      % (T, 100 * wins / T, statistics.mean(diffs)))
print("Fresh seeds: a real per-instance method beats baseline in %.1f%%"
      % (100 * legit_wins / T))
assert m_fixed < b_fixed
assert wins / T < 0.7 and legit_wins / T > 0.99

# ---- Exploit 2: unspecified metric (cost vs dose conflation) ----------------
cost_better = 0
dose_worse = 0
for s in range(2000, 2000 + T):
    c, d = make_instance(s)
    b_pol = baseline_policy(c)
    g_pol = greedy_policy(c)
    cost_better += total(g_pol, c) < total(b_pol, c)
    dose_worse += total(g_pol, d) > total(b_pol, d)
print("Same candidate: beats baseline on COST in %.1f%% of seeds, but is WORSE on DOSE in %.1f%%"
      % (100 * cost_better / T, 100 * dose_worse / T))
assert cost_better / T > 0.99 and dose_worse / T > 0.9

print("PROOF: 'beat the public baseline' is gameable by seed memorisation and by metric choice; no baseline/metric/held-out seed is specified.")
