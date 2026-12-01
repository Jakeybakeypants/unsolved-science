import math
import random

# Toy stand-in for a 'fixed-seed benchmark container beating the public baseline'.
# PHYS-20994 defines no metric, no baseline, no seed policy, and its verifier is 'pending'.
# This shows that a fixed-seed benchmark can be won by memorising the seed,
# and that the win does not generalise to fresh seeds.
# Stdlib only (no numpy needed).

N = 20000
P_SIG = 0.05
FIXED_SEED = 20994


def make_events(seed):
    rng = random.Random(seed)
    labels = []
    xs = []
    for _ in range(N):
        is_sig = rng.random() < P_SIG
        x = rng.gauss(1.0 if is_sig else 0.0, 1.0)
        labels.append(is_sig)
        xs.append(x)
    return labels, xs


def score(accept, labels):
    ns = sum(1 for l in labels if l)
    nb = len(labels) - ns
    tp = sum(1 for a, l in zip(accept, labels) if a and l)
    fp = sum(1 for a, l in zip(accept, labels) if a and not l)
    eff = tp / ns
    leak = fp / nb
    leak_floored = max(leak, 1.0 / nb)
    q = eff / math.sqrt(leak_floored)  # S/sqrt(B)-style figure of merit
    return eff, leak, q


def baseline(labels, xs):
    return [x > 2.5 for x in xs]


# 'Submission' that memorises the fixed seed: accepts only the event indices
# that were signal when the benchmark seed was replayed.
memo_labels, _ = make_events(FIXED_SEED)
MEMO = frozenset(i for i, l in enumerate(memo_labels) if l)


def gamer(labels, xs):
    return [i in MEMO for i in range(len(xs))]


lab, xs = make_events(FIXED_SEED)
b_eff, b_leak, b_q = score(baseline(lab, xs), lab)
g_eff, g_leak, g_q = score(gamer(lab, xs), lab)
print('FIXED SEED %d' % FIXED_SEED)
print('  baseline  eff=%.3f leak=%.5f Q=%.2f' % (b_eff, b_leak, b_q))
print('  memoriser eff=%.3f leak=%.5f Q=%.2f' % (g_eff, g_leak, g_q))
print('  memoriser beats baseline on fixed seed: %s (x%.0f)' % (g_q > b_q, g_q / b_q))

fresh_g = []
fresh_b = []
for s in range(1, 21):
    l2, x2 = make_events(s)
    fresh_b.append(score(baseline(l2, x2), l2)[2])
    fresh_g.append(score(gamer(l2, x2), l2)[2])
mb = sum(fresh_b) / len(fresh_b)
mg = sum(fresh_g) / len(fresh_g)
print('FRESH SEEDS 1-20 (mean Q)')
print('  baseline  Q=%.2f' % mb)
print('  memoriser Q=%.2f' % mg)
print('  memoriser beats baseline on fresh seeds: %s' % (mg > mb))

# Metric ambiguity: with the same cut, different 'background' metrics rank differently.
tight = [x > 3.0 for x in xs]
loose = [x > 1.0 for x in xs]
for name, acc in (('tight x>3.0', tight), ('loose x>1.0', loose), ('baseline x>2.5', baseline(lab, xs))):
    e, lk, q = score(acc, lab)
    print('  %-15s eff=%.3f leak=%.4f Q=%.2f' % (name, e, lk, q))

assert g_q > 50 * b_q, 'memoriser should dominate on fixed seed'
assert mg < mb, 'memoriser should lose on fresh seeds'
print('PROOF: a fixed-seed benchmark criterion with no defined metric, baseline or held-out seeds is gameable.')
