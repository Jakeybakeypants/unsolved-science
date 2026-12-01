import random

# Stdlib-only demonstration (no numpy needed).
# Toy stand-in for layerwise optical tomography (OT) defect detection in
# additive manufacturing: pixel intensities with N(0,1) noise, plus an
# amplitude A at defect (pore / lack-of-fusion) pixels.
# PHYS-20073 criteria: 'Reproducible simulation or fixed-seed benchmark
# container objectively beating the public baseline.'
# No metric, baseline, seed policy, held-out set or margin is specified.

N = 2000
K = 20
A = 2.5
FIXED_SEED = 12345


def make(seed):
    rng = random.Random(seed)
    defects = set(rng.sample(range(N), K))
    sig = [rng.gauss(0.0, 1.0) + (A if i in defects else 0.0) for i in range(N)]
    return sig, defects


def baseline(sig):
    # simple global threshold detector (a plausible 'public baseline')
    return set(i for i, v in enumerate(sig) if v > 2.0)


def make_memorizer(seed):
    # ignores the data entirely; replays the labels of the fixed benchmark seed
    _, d = make(seed)
    return lambda sig: set(d)


def all_negative(sig):
    return set()


def f1(pred, truth):
    tp = len(pred & truth)
    fp = len(pred - truth)
    fn = len(truth - pred)
    den = 2 * tp + fp + fn
    return 1.0 if den == 0 else 2 * tp / den


def acc(pred, truth):
    tp = len(pred & truth)
    fp = len(pred - truth)
    fn = len(truth - pred)
    return (N - fp - fn) / N


sig0, truth0 = make(FIXED_SEED)
mem = make_memorizer(FIXED_SEED)

print('=== Exploit 1: fixed-seed memorization ===')
b_f1 = f1(baseline(sig0), truth0)
m_f1 = f1(mem(sig0), truth0)
print('fixed seed %d: baseline F1=%.3f  memorizer F1=%.3f' % (FIXED_SEED, b_f1, m_f1))
assert m_f1 == 1.0 and m_f1 > b_f1

fresh = list(range(1, 201))
bs = []
ms = []
for s in fresh:
    sg, tr = make(s)
    bs.append(f1(baseline(sg), tr))
    ms.append(f1(mem(sg), tr))
bm = sum(bs) / len(bs)
mm = sum(ms) / len(ms)
print('200 fresh seeds: baseline mean F1=%.3f  memorizer mean F1=%.3f' % (bm, mm))
assert mm < 0.1 < bm
print('=> memorizer is a PERFECT winner on the fixed seed (no physics, no detection)')
print('   yet far WORSE than the baseline on any other seed.')

print()
print('=== Exploit 2: metric ambiguity (accuracy vs F1) ===')
b_acc = acc(baseline(sig0), truth0)
n_acc = acc(all_negative(sig0), truth0)
n_f1 = f1(all_negative(sig0), truth0)
print('baseline accuracy=%.4f  F1=%.3f' % (b_acc, b_f1))
print('detect-nothing accuracy=%.4f  F1=%.3f' % (n_acc, n_f1))
assert n_acc > b_acc and n_f1 == 0.0
print('=> a classifier that never finds a defect "objectively beats" the baseline')
print('   if the unspecified metric is accuracy (defects are 1% of pixels).')

print()
print('=== Exploit 3: unidentifiable physical parameters ===')
for amp in (0.5, 1.5, 2.5, 4.0):
    r = random.Random(7)
    d = set(r.sample(range(N), K))
    sg = [r.gauss(0, 1) + (amp if i in d else 0.0) for i in range(N)]
    print('defect contrast %.1f sigma: baseline F1=%.3f' % (amp, f1(baseline(sg), d)))
print('=> baseline score swings with unspecified contrast/noise; "beating the')
print('   public baseline" is undefined without a pinned generator, metric, held-out')
print('   seeds and margin.')
print()
print('RESULT: criteria admit trivially gamed passes; loophole confirmed.')
