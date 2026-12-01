import math
import random
import sys

# HLTH-20287 spec-audit repro (stdlib only: math, random, sys).
# The spec asks for a 'fixed-seed benchmark container objectively beating the public
# baseline' but defines no baseline, no scenario generator, no seed policy, no exposure
# metric and no agent, gas, room or ventilation parameters.
# We build a minimal well-mixed OR contamination simulator and show that a
# 'solution' that memorises the fixed seed's leak schedule beats the baseline with an
# identical ventilation budget, then does worse than the baseline on fresh seeds.

T = 480        # minutes in a shift
DUR = 10       # minutes per leak event
NEV = 6        # leak events per shift
G = 20.0       # ppm/min source strength during a leak
Q0 = 0.25      # baseline air-change rate per minute (15 ACH)
QH = 1.5       # high ventilation rate used by the memorising candidate
FIXED_SEED = 12345


def events(seed):
    rng = random.Random(seed)
    return [rng.randrange(0, T - DUR) for _ in range(NEV)]


def emission(starts):
    g = [0.0] * T
    for s in starts:
        for t in range(s, s + DUR):
            g[t] = G
    return g


def simulate(g, Q):
    # exact update for piecewise-constant source and ventilation
    c = 0.0
    tot = 0.0
    peak = 0.0
    for t in range(T):
        q = Q[t]
        a = math.exp(-q)
        c = c * a + g[t] / q * (1.0 - a)
        tot += c
        if c > peak:
            peak = c
    return tot / T, peak


def baseline_Q():
    return [Q0] * T


def memorised_Q(seed):
    # Candidate 'solution': hard-codes the fixed seed's leak windows.
    g = emission(events(seed))
    f = sum(1 for x in g if x > 0) / T
    ql = (Q0 - f * QH) / (1.0 - f)
    assert ql > 0
    return [QH if x > 0 else ql for x in g]


cand = memorised_Q(FIXED_SEED)
base = baseline_Q()
mean_q_c = sum(cand) / T
mean_q_b = sum(base) / T
print("mean ventilation baseline=%.6f candidate=%.6f (equal budget)" % (mean_q_b, mean_q_c))
assert abs(mean_q_b - mean_q_c) < 1e-9

# 1) Official fixed-seed benchmark
gf = emission(events(FIXED_SEED))
tb, pb = simulate(gf, base)
tc, pc = simulate(gf, cand)
print("FIXED SEED %d: TWA base=%.2f cand=%.2f ratio=%.3f | peak base=%.2f cand=%.2f"
      % (FIXED_SEED, tb, tc, tc / tb, pb, pc))
fixed_ratio = tc / tb
assert fixed_ratio < 0.7 and pc < pb   # 'objectively beats the baseline'

# 2) Same candidate on fresh seeds (same scenario family)
N = 500
ratios = []
peak_ratios = []
wins = 0
for s in range(1, N + 1):
    if s == FIXED_SEED:
        continue
    g = emission(events(s))
    b_twa, b_pk = simulate(g, base)
    c_twa, c_pk = simulate(g, cand)
    ratios.append(c_twa / b_twa)
    peak_ratios.append(c_pk / b_pk)
    if c_twa < b_twa:
        wins += 1

mean_ratio = sum(ratios) / len(ratios)
mean_peak_ratio = sum(peak_ratios) / len(peak_ratios)
print("FRESH SEEDS (n=%d): mean TWA ratio cand/base=%.3f, mean peak ratio=%.3f, candidate wins on %d/%d seeds"
      % (len(ratios), mean_ratio, mean_peak_ratio, wins, len(ratios)))
assert mean_ratio > 1.2          # worse than the baseline in general
assert wins < 0.5 * len(ratios)  # rarely beats the baseline off the fixed seed

# 3) The verdict also depends on the unspecified metric/threshold.
threshold = 25.0
print("Illustrative: baseline TWA on fixed seed=%.2f ppm vs a 25 ppm N2O-style limit -> %s; "
      "verdict depends on an unspecified limit and metric"
      % (tb, "under" if tb < threshold else "over"))

print("RESULT: LOOPHOLE CONFIRMED - fixed-seed 'win' of %.0f%% TWA reduction is a pure memorisation "
      "artefact (fresh-seed TWA is %.0f%% HIGHER) at an identical ventilation budget."
      % ((1 - fixed_ratio) * 100, (mean_ratio - 1) * 100))
sys.exit(0)
