import math
import random

# Model of the spec: 'fixed-seed benchmark container objectively beating the public baseline'.
# The spec defines no metric, no baseline, no dataset, no seed policy, and the
# source (2003 DICOM modality worklist operating-data paper) has no simulable target.
# We show that, with an undefined metric and a fixed seed, a trivial 'solver'
# that memorizes the seed beats any baseline while being useless on fresh seeds.

def make_worklist(seed, n=200):
    r = random.Random(seed)
    # each entry: (patient_id, modality, scheduled_slot); mismatch = demographics error
    return [(r.randrange(10**6), r.choice(['CT','MR','US','XR']), r.randrange(480)) for _ in range(n)]

def error_flags(seed, n=200, p=0.07):
    r = random.Random(seed + 999)
    return [r.random() < p for _ in range(n)]

def baseline(entries):
    # public baseline: flags nothing (undefined in spec, any choice is arbitrary)
    return [False] * len(entries)

FIXED_SEED = 12345  # spec never says whether seed is hidden or public

def overfit_solver(entries, seed_cache={}):
    # memorizes ground truth for the fixed seed: lookup, zero modelling
    key = tuple(entries[:5])
    if key in seed_cache:
        return seed_cache[key]
    return [False] * len(entries)

def f1(pred, truth):
    tp = sum(p and t for p, t in zip(pred, truth))
    fp = sum(p and not t for p, t in zip(pred, truth))
    fn = sum((not p) and t for p, t in zip(pred, truth))
    d = 2 * tp + fp + fn
    return 2 * tp / d if d else 1.0

def accuracy(pred, truth):
    return sum(p == t for p, t in zip(pred, truth)) / len(truth)

entries = make_worklist(FIXED_SEED)
truth = error_flags(FIXED_SEED)
cache = {tuple(entries[:5]): truth}

b = baseline(entries)
s = overfit_solver(entries, cache)
print('Fixed seed: baseline F1=%.3f acc=%.3f | memorizer F1=%.3f acc=%.3f' % (
    f1(b, truth), accuracy(b, truth), f1(s, truth), accuracy(s, truth)))

# Metric ambiguity: the do-nothing baseline wins on accuracy-like metrics vs a real detector.
r = random.Random(7)
real = [r.random() < 0.5 for _ in truth]  # noisy honest detector
print('Metric conflation: honest noisy detector F1=%.3f acc=%.3f; null baseline acc=%.3f F1=%.3f' % (
    f1(real, truth), accuracy(real, truth), accuracy(b, truth), f1(b, truth)))

# Fresh seeds: memorizer collapses to baseline
res = []
for sd in range(1, 21):
    e = make_worklist(sd); t = error_flags(sd)
    res.append(f1(overfit_solver(e, cache), t))
print('Fresh-seed memorizer mean F1 = %.3f (20 seeds)' % (sum(res) / len(res)))
assert f1(s, truth) == 1.0 and f1(b, truth) == 0.0 and sum(res) == 0.0
print('PROOF: perfect score on fixed seed, zero generalization; verifier cannot distinguish. Also verifier_repo is pending, so no executable check exists.')
