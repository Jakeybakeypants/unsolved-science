import math
import random

# Pure-stdlib demonstration (no numpy needed).
# PHYS-20752 criteria: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.'  No metric, dataset, baseline, split,
# or seed policy is specified. Two code-demonstrable exploits follow.

L = 200
THICK = 10


def rsp(hu):
    # crude HU -> relative stopping power (linear), dose-relevant observable
    return max(0.0, 1.0 + 0.0006 * (hu - 40.0))


def make_case(rng):
    s = rng.randint(20, 170)
    truth = []
    for i in range(L):
        base = 1000.0 if s <= i < s + THICK else 40.0
        truth.append(base + rng.gauss(0, 20))
    mr = tuple(round(t + rng.gauss(0, 30), 3) for t in truth)  # model input
    return {'s': s, 'truth': truth, 'mr': mr}


def make_set(seed, n=40):
    rng = random.Random(seed)
    return [make_case(rng) for _ in range(n)]


def mae(pred, truth):
    return sum(abs(p - t) for p, t in zip(pred, truth)) / len(truth)


def wepl_err(pred, truth):
    return abs(sum(rsp(p) for p in pred) - sum(rsp(t) for t in truth))


def bone_profile(start):
    return [1000.0 if start <= i < start + THICK else 40.0 for i in range(L)]


# 'Public baseline': right bone thickness, but bone displaced by 6 voxels.
def baseline(case):
    return bone_profile(case['s'] + 6)


# Candidate A: soft tissue everywhere (misses bone completely).
def candidate_soft(case):
    return [40.0] * L


def evaluate(model, cases):
    m = sum(mae(model(c), c['truth']) for c in cases) / len(cases)
    w = sum(wepl_err(model(c), c['truth']) for c in cases) / len(cases)
    return m, w


print('=== Exploit 1: unspecified metric -> conflated observables ===')
cases = make_set(2025)
bm, bw = evaluate(baseline, cases)
cm, cw = evaluate(candidate_soft, cases)
print('baseline  MAE(HU)=%.2f  WEPL err=%.3f' % (bm, bw))
print('candidate MAE(HU)=%.2f  WEPL err=%.3f' % (cm, cw))
print('candidate beats baseline on MAE:', cm < bm)
print('candidate beats baseline on dose-relevant WEPL:', cw < bw)
assert cm < bm, 'expected candidate to win on MAE'
assert cw > 5 * bw, 'expected candidate to lose badly on WEPL'
print('=> Same submission is both "objectively beating" and clearly worse than the\n'
      '   baseline depending on which unstated metric is used.')

print()
print('=== Exploit 2: fixed-seed overfitting (memorisation) ===')
FIXED_SEED = 1234
test_fixed = make_set(FIXED_SEED)
memory = {c['mr']: c['truth'] for c in test_fixed}  # leaks the fixed-seed test set


def memorizer(case):
    if case['mr'] in memory:
        return memory[case['mr']]
    return [-1000.0] * L  # useless off the memorised set


def soft_baseline(case):
    return [40.0] * L


fm, _ = evaluate(memorizer, test_fixed)
fb, _ = evaluate(soft_baseline, test_fixed)
print('fixed seed %d: memorizer MAE=%.3f vs baseline MAE=%.2f' % (FIXED_SEED, fm, fb))
assert fm < fb
fresh = make_set(777)
rm, _ = evaluate(memorizer, fresh)
rb, _ = evaluate(soft_baseline, fresh)
print('fresh seed 777: memorizer MAE=%.2f vs baseline MAE=%.2f' % (rm, rb))
assert rm > 10 * rb
print('=> A zero-generalisation lookup table "beats" the baseline on the fixed seed\n'
      '   (MAE ~0) and is >10x worse on any fresh split. No held-out split or\n'
      '   seed policy is mandated.')
print('\nPROOF COMPLETE: both loopholes demonstrated.')
