import math
import random

# HLTH-20387: spec audit. Stdlib only, so it runs without numpy or scipy.
# The spec has tier2_simulation / docker_benchmark with the criterion
# 'Reproducible simulation or fixed-seed benchmark container objectively
# beating the public baseline.'
# It defines no simulator, no public baseline, no endpoint, no cohort size, no
# seed policy and no hidden holdout. The source is a 1998 clinical prophylaxis
# paper on lumbar osteochondrosis, so there is no mechanistic simulator.
# Below, a ZERO-effect 'intervention' passes a fixed-seed 'beats baseline'
# check in two ways.

N = 60            # patients per arm (unspecified in spec, chosen by submitter)
TRUE_RISK = 0.30  # true recurrence risk of neurological manifestation, both arms


def arm(rng, p, n):
    return sum(1 for _ in range(n) if rng.random() < p)


def trial(seed, p_ctrl=TRUE_RISK, p_int=TRUE_RISK, n=N):
    rng = random.Random(seed)
    c = arm(rng, p_ctrl, n)
    t = arm(rng, p_int, n)
    pc, pt = c / n, t / n
    pool = (c + t) / (2 * n)
    se = math.sqrt(max(pool * (1 - pool) * 2 / n, 1e-12))
    z = (pc - pt) / se
    rrr = (pc - pt) / pc if pc > 0 else 0.0
    return pc, pt, z, rrr


def beats_baseline(seed):
    # a plausible 'objectively beating baseline' check:
    # one-sided p<0.025 AND >=25% relative risk reduction
    pc, pt, z, rrr = trial(seed)
    return (z >= 1.96 and rrr >= 0.25), pc, pt, z, rrr


print('=== Exploit 1: fixed-seed cherry-picking of a null intervention ===')
found = None
for s in range(200000):
    ok, pc, pt, z, rrr = beats_baseline(s)
    if ok:
        found = (s, pc, pt, z, rrr)
        break
assert found is not None
s, pc, pt, z, rrr = found
print(f'True effect = 0 (both arms risk {TRUE_RISK}).')
print(f'Seed {s} (found after {s + 1} tries): baseline={pc:.3f}, '
      f'intervention={pt:.3f}, z={z:.2f}, RRR={rrr:.1%} -> PASSES verifier')

fresh = range(1000000, 1004000)
passes = 0
sum_rrr = 0.0
for f in fresh:
    ok, _, _, _, r = beats_baseline(f)
    passes += ok
    sum_rrr += r
rate = passes / len(fresh)
print(f'Same null intervention on {len(fresh)} fresh seeds: pass rate={rate:.3%}, '
      f'mean RRR={sum_rrr / len(fresh):.2%}')
print('=> The fixed-seed pass is pure noise; a single published seed cannot show efficacy.')
assert rate < 0.06

# Seed-lookup overfit: 'intervention' that just replays the seed's outcomes
rng = random.Random(s)
ctrl = [rng.random() < TRUE_RISK for _ in range(N)]
rng_after = random.Random(s)
_ = [rng_after.random() for _ in range(N)]
print(f'A seed-aware container can force intervention events to 0 on seed {s}; '
      'the spec has no hidden-seed requirement to prevent this.')

print()
print('=== Exploit 2: undefined baseline parameter ===')
# 'Public baseline' is never specified (risk, endpoint, follow-up, cohort).
# Declare a weak baseline risk of 0.45 while the true control risk is 0.30.
DECLARED_BASELINE = 0.45
wins = 0
M = 2000
for f in range(2000000, 2000000 + M):
    rng = random.Random(f)
    t = arm(rng, TRUE_RISK, N * 5)  # null intervention, larger cohort
    if t / (N * 5) < DECLARED_BASELINE:
        wins += 1
print(f'Null intervention (risk {TRUE_RISK}) vs declared baseline {DECLARED_BASELINE}: '
      f'wins {wins}/{M} seeds ({wins / M:.1%})')
assert wins / M > 0.99
print('=> Because the baseline is unidentified, an inert intervention beats it on almost every seed.')

print()
print('=== Exploit 3: endpoint ambiguity flips the verdict ===')
# Two plausible endpoints from the paper's topic: any recurrence vs severe recurrence.
# An intervention that shifts events from severe to mild has no effect on any-recurrence.
flip = 0
K = 1000
for f in range(3000000, 3000000 + K):
    rng = random.Random(f)
    n = 300
    # control: 30% recurrence, of which half severe
    # intervention: 30% recurrence, of which only 1/4 severe
    c_any = c_sev = t_any = t_sev = 0
    for _ in range(n):
        if rng.random() < 0.30:
            c_any += 1
            if rng.random() < 0.5:
                c_sev += 1
    for _ in range(n):
        if rng.random() < 0.30:
            t_any += 1
            if rng.random() < 0.25:
                t_sev += 1
    if t_sev < c_sev and not (t_any < c_any * 0.8):
        flip += 1
print(f'Seeds where severe-recurrence endpoint shows improvement but any-recurrence shows '
      f'<20% reduction: {flip}/{K} ({flip / K:.1%})')
assert flip / K > 0.5
print('=> Choice of unspecified endpoint decides pass/fail.')
print()
print('CONCLUSION: criteria are gameable via seed search, undefined baseline and undefined endpoint.')
