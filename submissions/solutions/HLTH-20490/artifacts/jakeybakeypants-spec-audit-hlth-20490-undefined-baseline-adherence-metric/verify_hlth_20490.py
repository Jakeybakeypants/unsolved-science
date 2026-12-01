import math
import random

WEEKS = 12
PRESC_SESSIONS = 3
PRESC_MINUTES = 30


def poisson(rng, lam):
    limit = math.exp(-lam)
    k = 0
    p = 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def make_user(rng, hazard, lam):
    counts = [0] * WEEKS
    for w in range(WEEKS):
        if rng.random() < hazard:
            break
        counts[w] = poisson(rng, lam)
    return counts


def cohort(rng, n, hazard, lam):
    return [make_user(rng, hazard, lam) for _ in range(n)]


def metrics(users, dur):
    n = len(users)
    retention = sum(1 for c in users if c[-1] > 0) / n
    freq = sum(sum(c) for c in users) / (n * WEEKS * PRESC_SESSIONS)
    dose = freq * PRESC_SESSIONS * dur / PRESC_MINUTES
    capped = sum(min(x, PRESC_SESSIONS) for c in users for x in c) / (n * WEEKS * PRESC_SESSIONS)
    return {
        'retention_last_week': retention,
        'sessions_vs_prescribed': freq,
        'minutes_vs_prescribed': dose,
        'capped_weekly_adherence': capped,
    }


# ---- Part 1: metric shopping -------------------------------------------
# Public 'baseline' arm A: slow dropout, 2.5 sessions/week, 10 min each.
# Candidate arm B: fast dropout, 6 sessions/week, 3 min each.
# The catalog criterion says only 'objectively beating the public baseline'
# but never defines the adherence metric, so the winner depends on the choice.
rng = random.Random(1)
N = 1500
users_a = cohort(rng, N, 0.05, 2.5)
users_b = cohort(rng, N, 0.15, 6.0)
ma = metrics(users_a, 10)
mb = metrics(users_b, 3)
print('PART 1: same two arms, four plausible adherence definitions')
winners = set()
for key in ma:
    w = 'B' if mb[key] > ma[key] else 'A'
    winners.add(w)
    print('  %-26s baseline A=%.3f  candidate B=%.3f  -> winner %s' % (key, ma[key], mb[key], w))
assert winners == {'A', 'B'}, 'expected the ranking to flip across definitions'
print('  => B beats the baseline under some definitions and loses under others.')

# ---- Part 2: fixed-seed shopping with a NULL intervention ----------------
# Treatment and baseline are drawn from the IDENTICAL distribution (true effect = 0).
# A fixed-seed benchmark with no margin / significance rule / seed set lets the
# contributor pick the seed on which the null 'intervention' wins.
wins = 0
big_wins = 0
best = (-1.0, None)
diffs = []
NSEEDS = 300
for seed in range(NSEEDS):
    r = random.Random(seed)
    base = metrics(cohort(r, 40, 0.05, 2.5), 10)['sessions_vs_prescribed']
    trt = metrics(cohort(r, 40, 0.05, 2.5), 10)['sessions_vs_prescribed']
    d = trt - base
    diffs.append(d)
    if d > 0:
        wins += 1
    if d > 0.05:
        big_wins += 1
    if d > best[0]:
        best = (d, seed)
mean_diff = sum(diffs) / len(diffs)
print('PART 2: null intervention (identical to baseline), %d seeds, n=40 per arm' % NSEEDS)
print('  mean difference over seeds = %.4f (true effect is exactly 0)' % mean_diff)
print('  seeds where null arm beats baseline: %d / %d' % (wins, NSEEDS))
print('  seeds where null arm beats baseline by > 0.05 absolute adherence: %d / %d' % (big_wins, NSEEDS))
print('  best seed = %s with spurious improvement = %.4f' % (best[1], best[0]))
assert wins >= 1 and big_wins >= 1

print('PROOF: HLTH-20490 criteria define no adherence metric, no baseline, no margin and no seed policy;')
print('       the winner can be chosen by definition shopping (Part 1) or seed shopping (Part 2).')
