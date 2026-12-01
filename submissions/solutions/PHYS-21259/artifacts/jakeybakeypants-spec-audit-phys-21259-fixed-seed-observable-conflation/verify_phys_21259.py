import math
import random

# Stdlib-only repro (no numpy/scipy needed).
# PHYS-21259: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# The spec names no simulator, observable, metric, baseline, or held-out seed policy.

# ---------- Exploit A: fixed-seed memorisation beats the 'baseline' ----------
SIGMA = 3.0
DOSES = [0.5 * i for i in range(1, 41)]

def truth(x):
    return 100.0 * (1.0 - math.exp(-0.08 * x))

def measure(seed):
    r = random.Random(seed)
    return [truth(x) + r.gauss(0.0, SIGMA) for x in DOSES]

def rmse(pred, obs):
    return math.sqrt(sum((p - o) ** 2 for p, o in zip(pred, obs)) / len(obs))

FIXED_SEED = 12345  # a published fixed seed is part of the spec
obs_fixed = measure(FIXED_SEED)

# Public baseline = the physically correct model.
baseline_pred = [truth(x) for x in DOSES]
# Gaming submission: it regenerates the public seed's noise and returns a lookup table.
cheat_pred = measure(FIXED_SEED)

b_fixed = rmse(baseline_pred, obs_fixed)
c_fixed = rmse(cheat_pred, obs_fixed)
print(f'[A] fixed-seed RMSE: baseline={b_fixed:.3f}  memoriser={c_fixed:.3f}')
print(f'[A] memoriser "objectively beats baseline" on fixed seed: {c_fixed < b_fixed}')

b_list, c_list = [], []
for s in range(1000, 1200):
    o = measure(s)
    b_list.append(rmse(baseline_pred, o))
    c_list.append(rmse(cheat_pred, o))
b_m = sum(b_list) / len(b_list)
c_m = sum(c_list) / len(c_list)
print(f'[A] fresh-seed mean RMSE (200 seeds): baseline={b_m:.3f}  memoriser={c_m:.3f}')
print(f'[A] memoriser worse on held-out seeds: {c_m > b_m}')
assert c_fixed < b_fixed and c_m > b_m

# ---------- Exploit B: observable conflation (cell removal vs dissolved AOM removal) ----------
# Toy electrocoagulation dose-response (q = charge loading, arbitrary units).
def cell_removal_pct(q):
    return 100.0 * (1.0 - math.exp(-0.25 * q))

def doc_removal_pct(q):
    # Dissolved AOM: partial floc removal plus intracellular release from lysis.
    dissolved = 100.0 * (1.0 - 0.35 * (1.0 - math.exp(-0.2 * q)))
    release = 12.0 * q * math.exp(-q / 3.0)
    return 100.0 - (dissolved + release)

qs = [0.1 * i for i in range(0, 101)]
q_cell = max(qs, key=cell_removal_pct)
q_doc = max(qs, key=doc_removal_pct)
print(f'[B] dose maximising cell removal q={q_cell:.1f}, dose maximising AOM removal q={q_doc:.1f}')

q = 3.0
print(f'[B] at q={q}: cell removal={cell_removal_pct(q):.1f}%  dissolved-AOM removal={doc_removal_pct(q):.1f}%')

q = 10.0
baseline_doc = doc_removal_pct(q)    # baseline scored on AOM (DOC) removal
claimed_cells = cell_removal_pct(q)  # submission scored on cell/turbidity removal
print(f'[B] same process, same dose q={q}: baseline(DOC)={baseline_doc:.1f}%  claimed(cells)={claimed_cells:.1f}%')
print(f'[B] spurious "improvement" of {claimed_cells - baseline_doc:.1f} points with zero process change')
assert claimed_cells - baseline_doc > 60
assert doc_removal_pct(3.0) < 5 < cell_removal_pct(3.0)

print('PROOF COMPLETE: fixed-seed benchmark is overfittable and the observable is unspecified.')
