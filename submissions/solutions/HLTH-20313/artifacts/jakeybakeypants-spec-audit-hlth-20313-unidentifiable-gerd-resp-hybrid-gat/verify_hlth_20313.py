import math
import random

# Pure stdlib. No numpy / scipy needed.

# PART 1: exact non-identifiability of the GERD <-> respiratory 'interrelation'.
# The title asks for 'evidence of interrelation' but fixes no estimand.
# Three opposite causal stories produce the SAME observational joint law.

pO = 0.30                       # obesity (confounder) prevalence
pG_given_O = {0: 0.10, 1: 0.35}  # GERD
pA_given_O = {0: 0.05, 1: 0.15}  # respiratory disease (asthma-like)


def bern(p, x):
    return p if x == 1 else 1.0 - p


# Model C: confounding only, zero causal effect GERD -> respiratory disease
jointC = {}
for g in (0, 1):
    for a in (0, 1):
        s = 0.0
        for o in (0, 1):
            s += bern(pO, o) * bern(pG_given_O[o], g) * bern(pA_given_O[o], a)
        jointC[(g, a)] = s

pG = {g: jointC[(g, 0)] + jointC[(g, 1)] for g in (0, 1)}
pA = {a: jointC[(0, a)] + jointC[(1, a)] for a in (0, 1)}

# Model A: GERD causes respiratory disease: P(G) P(A|G)
jointA = {}
for g in (0, 1):
    pa1_g = jointC[(g, 1)] / pG[g]
    for a in (0, 1):
        jointA[(g, a)] = pG[g] * bern(pa1_g, a)

# Model B: respiratory disease causes GERD (reverse causation): P(A) P(G|A)
jointB = {}
for a in (0, 1):
    pg1_a = jointC[(1, a)] / pA[a]
    for g in (0, 1):
        jointB[(g, a)] = pA[a] * bern(pg1_a, g)

maxdiff = max(abs(jointA[k] - jointC[k]) for k in jointC)
maxdiff = max(maxdiff, max(abs(jointB[k] - jointC[k]) for k in jointC))

causal_C = 0.0
causal_A = jointC[(1, 1)] / pG[1] - jointC[(0, 1)] / pG[0]
causal_B = 0.0  # in model B, GERD has no effect on A by construction

print('PART 1: observational joint laws of 3 incompatible causal models')
print('  max |joint difference| across models = %.3e' % maxdiff)
print('  do(GERD) effect on P(resp): confounding-only=%.4f, GERD->resp=%.4f, resp->GERD=%.4f' % (causal_C, causal_A, causal_B))
assert maxdiff < 1e-12
assert causal_A > 0.03

# PART 2: a fixed-seed 'reproducible in-silico screen' reports a significant
# association when the true causal effect is exactly zero.


def simulate(seed, n=6000):
    rng = random.Random(seed)
    tab = {}
    for _ in range(n):
        o = 1 if rng.random() < pO else 0
        g = 1 if rng.random() < pG_given_O[o] else 0
        a = 1 if rng.random() < pA_given_O[o] else 0
        tab[(o, g, a)] = tab.get((o, g, a), 0) + 1
    return tab


def crude_or_z(tab):
    c = {}
    for (o, g, a), v in tab.items():
        c[(g, a)] = c.get((g, a), 0) + v
    a_, b_, c_, d_ = c.get((1, 1), 0), c.get((1, 0), 0), c.get((0, 1), 0), c.get((0, 0), 0)
    a_, b_, c_, d_ = a_ + 0.5, b_ + 0.5, c_ + 0.5, d_ + 0.5
    lor = math.log(a_ * d_ / (b_ * c_))
    se = math.sqrt(1 / a_ + 1 / b_ + 1 / c_ + 1 / d_)
    return math.exp(lor), lor / se


def mh_or(tab):
    num = 0.0
    den = 0.0
    for o in (0, 1):
        a_ = tab.get((o, 1, 1), 0)
        b_ = tab.get((o, 1, 0), 0)
        c_ = tab.get((o, 0, 1), 0)
        d_ = tab.get((o, 0, 0), 0)
        n = a_ + b_ + c_ + d_
        if n:
            num += a_ * d_ / n
            den += b_ * c_ / n
    return num / den


nsig = 0
ors = []
mhs = []
seeds = list(range(20))
for s in seeds:
    t = simulate(s)
    o_, z = crude_or_z(t)
    ors.append(o_)
    mhs.append(mh_or(t))
    if z > 1.96:
        nsig += 1

print('PART 2: 20 seeds, true causal effect of GERD on resp disease = 0')
print('  crude OR mean = %.3f ; significant (z>1.96) in %d/20 seeds' % (sum(ors) / len(ors), nsig))
print('  obesity-adjusted MH OR mean = %.3f' % (sum(mhs) / len(mhs)))
assert nsig >= 15

# PART 3: the verification criteria as literally written.
# 'Two-stage validation: in-silico/analytical screening followed by lab
# confirmation OR expert review.' No threshold, estimand, or null is given.


def criteria_pass(stage1_artifact_present, lab_confirmation, expert_review):
    return bool(stage1_artifact_present and (lab_confirmation or expert_review))


claims = ['GERD causes respiratory disease', 'GERD does NOT cause respiratory disease', 'respiratory disease causes GERD']
results = [criteria_pass(True, False, True) for _ in claims]
print('PART 3: contradictory claims, SAME artifact, zero lab data, one expert review:')
for c, r in zip(claims, results):
    print('  PASS=%s  claim: %s' % (r, c))
assert all(results)
print('RESULT: loophole confirmed (unidentifiable estimand, confounded screen, optional lab stage, contradictory claims all pass)')
