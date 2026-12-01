import math
import random


def pearson(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


# ---------------------------------------------------------------
# Part A: 'search intensity' is undefined in SOC-20297. Two natural
# operationalizations (absolute scientific-search volume vs. scientific
# share of total search) give OPPOSITE signs for the same firms and
# the same outcome (invention-to-innovation conversion).
# ---------------------------------------------------------------
random.seed(20297)
n = 4000
logS_list, share_list, y_list = [], [], []
for _ in range(n):
    z = random.gauss(0, 1)              # latent firm capability / size
    e1 = random.gauss(0, 0.3)
    e2 = random.gauss(0, 0.3)
    logS = z + e1                        # scientific search volume (log)
    logD = z + e2                        # digital search volume (log)
    S = math.exp(logS)
    D = math.exp(logD)
    # conversion penalizes imbalance toward science, rewards capability
    y = z - (e1 - e2) + 0.1 * random.gauss(0, 1)
    logS_list.append(logS)
    share_list.append(S / (S + D))
    y_list.append(y)

r_volume = pearson(logS_list, y_list)
r_share = pearson(share_list, y_list)
print('Part A: same data, two valid readings of scientific search intensity')
print('  corr(log scientific search volume, conversion) = %.3f' % r_volume)
print('  corr(scientific share of total search, conversion) = %.3f' % r_share)
assert r_volume > 0.5 and r_share < -0.2
print('  => opposite signs; spec does not fix the construct, so any directional claim is gameable')

# ---------------------------------------------------------------
# Part B: no pre-registered operationalization or multiplicity rule.
# Under pure noise, trying K operationalizations and reporting the best
# yields a 'significant' finding most of the time.
# ---------------------------------------------------------------
random.seed(7)
K = 40
m = 100
trials = 150
thr = 1.96 / math.sqrt(m)
hits = 0
for _ in range(trials):
    yv = [random.gauss(0, 1) for _ in range(m)]
    best = 0.0
    for _k in range(K):
        xv = [random.gauss(0, 1) for _ in range(m)]
        r = abs(pearson(xv, yv))
        if r > best:
            best = r
    if best > thr:
        hits += 1
rate = hits / trials
print('Part B: pure-noise data, best of %d operationalizations' % K)
print('  fraction of null datasets with a nominally significant search-intensity effect: %.2f' % rate)
print('  analytic expectation 1-0.95^%d = %.2f' % (K, 1 - 0.95 ** K))
assert rate > 0.7

# ---------------------------------------------------------------
# Part C: literal reading of the criteria text. Stage 1 has no metric or
# threshold; stage 2 is 'lab confirmation OR expert review'. A lab is
# meaningless for a management-science problem, and the OR branch is
# unfalsifiable.
# ---------------------------------------------------------------
def literal_criteria(payload):
    stage1 = bool(payload.get('reproducible_screening'))
    stage2 = bool(payload.get('lab_confirmation')) or bool(payload.get('expert_review'))
    return stage1 and stage2


trivial = {'reproducible_screening': True, 'expert_review': True}
nonsense = {'reproducible_screening': True, 'expert_review': True, 'claim': 'search intensity has no effect'}
opposite = {'reproducible_screening': True, 'expert_review': True, 'claim': 'search intensity has a strong effect'}
res = [literal_criteria(p) for p in (trivial, nonsense, opposite)]
print('Part C: literal criteria accept contradictory claims:', res)
assert all(res)
print('verifier_repo is pending/ and tier3_hybrid_lab has no wet-lab analogue here: spec is not machine-checkable.')
print('RESULT: loophole demonstrated')
