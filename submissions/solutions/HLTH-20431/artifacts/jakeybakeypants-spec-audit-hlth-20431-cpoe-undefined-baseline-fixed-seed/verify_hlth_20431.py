import random
import math

# Stdlib-only demonstration (no numpy needed).
# HLTH-20431 verification: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# The spec defines no simulator, no metric, no baseline, no held-out seeds, so we model the
# most natural reading: a CPOE order-error alerting benchmark with a fixed seed.

N_ORDERS = 2000
PREV = 0.05
FIXED_SEED = 12345


def gen(seed):
    r = random.Random(seed)
    labels, sig = [], []
    for _ in range(N_ORDERS):
        e = r.random() < PREV
        labels.append(e)
        sig.append(r.gauss(1.5 if e else 0.0, 1.0))
    return labels, sig


def f1_from_flags(labels, flags):
    tp = sum(1 for l, f in zip(labels, flags) if l and f)
    fp = sum(1 for l, f in zip(labels, flags) if (not l) and f)
    fn = sum(1 for l, f in zip(labels, flags) if l and not f)
    if tp == 0:
        return 0.0
    p = tp / (tp + fp)
    r = tp / (tp + fn)
    return 2 * p * r / (p + r)


def thr_flags(sig, t):
    return [s > t for s in sig]


# ---------- Exploit 1: fixed-seed memorisation ----------
labels_fixed, sig_fixed = gen(FIXED_SEED)
memorised_error_idx = {i for i, l in enumerate(labels_fixed) if l}  # 'submission' = lookup table


def cheat_flags(n):
    return [i in memorised_error_idx for i in range(n)]


BASELINE_T = 1.0
base_fixed = f1_from_flags(labels_fixed, thr_flags(sig_fixed, BASELINE_T))
cheat_fixed = f1_from_flags(labels_fixed, cheat_flags(N_ORDERS))

held_seeds = list(range(1, 31))
cheat_held, base_held = [], []
for s in held_seeds:
    lab, sg = gen(s)
    cheat_held.append(f1_from_flags(lab, cheat_flags(N_ORDERS)))
    base_held.append(f1_from_flags(lab, thr_flags(sg, BASELINE_T)))
cheat_held_m = sum(cheat_held) / len(cheat_held)
base_held_m = sum(base_held) / len(base_held)

print('--- Exploit 1: fixed-seed lookup table ---')
print(f'fixed seed {FIXED_SEED}: baseline F1={base_fixed:.3f}  memoriser F1={cheat_fixed:.3f}')
print(f'30 held-out seeds : baseline F1={base_held_m:.3f}  memoriser F1={cheat_held_m:.3f}')
assert cheat_fixed == 1.0 and cheat_fixed > base_fixed          # passes the fixed-seed check perfectly
assert cheat_held_m < 0.15 < base_held_m                          # carries no real clinical signal

# ---------- Exploit 2: 'public baseline' is undefined ----------
# One and the same honest method gets opposite verdicts depending on which baseline is chosen.
HONEST_T = 1.0
weak_t, strong_t = 0.0, 1.75
res = {'honest': [], 'weak': [], 'strong': []}
for s in held_seeds:
    lab, sg = gen(1000 + s)
    res['honest'].append(f1_from_flags(lab, thr_flags(sg, HONEST_T)))
    res['weak'].append(f1_from_flags(lab, thr_flags(sg, weak_t)))
    res['strong'].append(f1_from_flags(lab, thr_flags(sg, strong_t)))
m = {k: sum(v) / len(v) for k, v in res.items()}
print('--- Exploit 2: baseline ambiguity (same method, same data) ---')
print(f"honest(t={HONEST_T}) F1={m['honest']:.3f} | 'public baseline' A (t={weak_t}) F1={m['weak']:.3f}"
      f" | 'public baseline' B (t={strong_t}) F1={m['strong']:.3f}")
beats_A = m['honest'] > m['weak']
beats_B = m['honest'] > m['strong']
print(f'beats baseline A: {beats_A}; beats baseline B: {beats_B}')
assert beats_A and not beats_B

# ---------- Exploit 3: metric choice flips the ranking ----------
# Accuracy: the trivial 'never alert' rule scores ~0.95 at 5% prevalence and beats the real detector.
lab, sg = gen(777)
acc = lambda fl: sum(1 for l, f in zip(lab, fl) if l == f) / len(lab)
acc_never = acc([False] * N_ORDERS)
acc_det = acc(thr_flags(sg, 1.0))
print('--- Exploit 3: metric ambiguity ---')
print(f'accuracy never-alert={acc_never:.3f} vs detector={acc_det:.3f}; '
      f'F1 never-alert=0.000 vs detector={f1_from_flags(lab, thr_flags(sg, 1.0)):.3f}')
assert acc_never > acc_det
print('CONFIRMED: criteria are gameable by seed memorisation, baseline and metric are unspecified.')
