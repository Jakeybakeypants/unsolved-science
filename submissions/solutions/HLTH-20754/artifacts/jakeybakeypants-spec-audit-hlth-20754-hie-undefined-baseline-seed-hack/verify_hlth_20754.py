import math
import random

# HLTH-20754 spec audit. Stdlib only.
# The catalog entry is a 2014 trade-press piece on health information exchanges (HIEs):
# 'who will pay for them is still an open question'. Yet verification is
# tier2_simulation / docker_benchmark with criteria
# 'fixed-seed benchmark container objectively beating the public baseline'.
# No simulator, metric, baseline value, seed policy, or stakeholder is defined
# (verifier_repo is 'pending'). Two concrete exploits follow.

# ---------------------------------------------------------------
# Exploit A: fixed seed / unspecified baseline -> a null policy 'beats' the baseline
# ---------------------------------------------------------------
MU, SD, N_COMM = 10.0, 25.0, 50  # toy HIE net-savings per community (arbitrary)


def simulate(seed):
    rng = random.Random(seed)
    return sum(rng.gauss(MU, SD) for _ in range(N_COMM)) / N_COMM


# 'public baseline' = the SAME policy evaluated at some fixed seed
baseline = simulate(12345)

# Contributor 'candidate' is the identical policy with zero real improvement;
# only the seed is searched.
best_seed, best_val = None, -1e18
beats = 0
for s in range(1, 2001):
    v = simulate(s)
    if v > baseline:
        beats += 1
    if v > best_val:
        best_seed, best_val = s, v

print('A. baseline score (seed 12345): %.3f' % baseline)
print('A. best of 2000 seeds for IDENTICAL policy: seed=%d score=%.3f (+%.3f over baseline)'
      % (best_seed, best_val, best_val - baseline))
print('A. seeds on which a no-op candidate beats the baseline: %d/2000' % beats)

# Held-out evaluation: fresh seeds show no real improvement
diffs = [simulate(10**6 + k) - baseline for k in range(1000)]
mean_d = sum(diffs) / len(diffs)
var = sum((d - mean_d) ** 2 for d in diffs) / (len(diffs) - 1)
se = math.sqrt(var / len(diffs))
print('A. held-out mean(candidate - baseline) = %.3f  (SE %.3f)' % (mean_d, se))
print('A. fraction of held-out seeds beating baseline: %.3f'
      % (sum(1 for d in diffs if d > 0) / len(diffs)))

assert best_val > baseline, 'seed search should beat the baseline'
assert beats > 0
# The 'win' comes from the seed, not from the policy. The true mean is identical.
assert abs(mean_d - (MU - baseline)) < 4 * se + 1e-9

# ---------------------------------------------------------------
# Exploit B: 'who pays' is not an observable. The winner flips with the stakeholder metric.
# ---------------------------------------------------------------
rng = random.Random(7)
C = 1.0  # HIE operating cost per community-year
HOSP_SHARE = 0.3  # share of benefit accruing to hospitals; the rest to insurers

surplus = {'provider_pays': 0.0, 'payer_pays': 0.0}
hosp = {'provider_pays': 0.0, 'payer_pays': 0.0}
ins = {'provider_pays': 0.0, 'payer_pays': 0.0}
n = 5000
for _ in range(n):
    B = math.exp(rng.gauss(0.0, 0.5))  # benefit of data exchange
    hb, ib = HOSP_SHARE * B, (1 - HOSP_SHARE) * B
    # model 1: hospitals fund the HIE
    hosp['provider_pays'] += hb - C
    ins['provider_pays'] += ib
    surplus['provider_pays'] += hb + ib - C
    # model 2: insurers fund the HIE
    hosp['payer_pays'] += hb
    ins['payer_pays'] += ib - C
    surplus['payer_pays'] += hb + ib - C

for d in (surplus, hosp, ins):
    for k in d:
        d[k] /= n

print('B. total surplus      : %s' % {k: round(v, 4) for k, v in surplus.items()})
print('B. hospital net       : %s' % {k: round(v, 4) for k, v in hosp.items()})
print('B. insurer net        : %s' % {k: round(v, 4) for k, v in ins.items()})

win_surplus = 'tie' if abs(surplus['provider_pays'] - surplus['payer_pays']) < 1e-9 else 'differs'
win_hosp = max(hosp, key=hosp.get)
win_ins = max(ins, key=ins.get)
print('B. winner by total surplus: %s; by hospital net: %s; by insurer net: %s'
      % (win_surplus, win_hosp, win_ins))

assert win_surplus == 'tie'
assert win_hosp == 'payer_pays' and win_ins == 'provider_pays'
print('PROOF: identical simulated world; metric choice alone flips the winner,')
print('and a seed search lets a no-op policy beat the undefined baseline.')
