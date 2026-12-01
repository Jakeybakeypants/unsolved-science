import math
import random

# Stdlib-only demonstration (no numpy needed).
# HLTH-20400 criteria text: 'Two-stage validation: reproducible in-silico / analytical
# screening followed by experimental lab confirmation or expert review.'
# The spec names no endpoint, population, effect size, alpha, sample size or
# held-out data, and stage 2 is an OR gate. We formalise the criteria literally.


def p_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def null_trial(seed, n):
    """Null world: metabolic disorder has NO effect on marginal bone loss."""
    rng = random.Random(seed)
    a = [rng.gauss(0, 1) for _ in range(n)]
    b = [rng.gauss(0, 1) for _ in range(n)]
    z = (sum(a) / n - sum(b) / n) / math.sqrt(2.0 / n)
    return p_two_sided(z)


def literal_gate(stage1_reproducible, lab_confirmed, expert_review):
    # Literal reading of the criteria: stage 1 AND (lab OR expert review)
    return stage1_reproducible and (lab_confirmed or expert_review)


# ---- Exploit A: fixed-seed cherry-picking is 'reproducible' by construction ----
N = 30
found = None
for s in range(1000):
    if null_trial(s, N) < 0.05:
        found = s
        break
assert found is not None
p_first = null_trial(found, N)
p_rerun = null_trial(found, N)
reproducible = (p_first == p_rerun)  # bit-identical rerun => passes 'reproducible'
print(f"[A] null data, cherry-picked seed={found}: p={p_first:.4f}, rerun identical={reproducible}")

# Independent replication of the same claim on fresh data (what a real check needs)
fresh = 3000
hits = sum(1 for s in range(10000, 10000 + fresh) if null_trial(s, 60) < 0.05)
print(f"[A] fresh-data replication rate of a null 'finding': {hits / fresh:.3f} (about alpha=0.05)")

# ---- Exploit B: forking paths, no pre-registered endpoint/subgroup ----
# 12 endpoints (bone loss, ISQ, failure, peri-implantitis, ...) x 6 metabolic
# subgroups (T1D, T2D, osteoporosis, obesity, thyroid, metabolic syndrome).
K = 12 * 6
contributors = 500
rng = random.Random(20400)
sig = 0
for _ in range(contributors):
    best = min(p_two_sided(rng.gauss(0, 1)) for _ in range(K))
    if best < 0.05:
        sig += 1
emp = sig / contributors
ana = 1 - 0.95 ** K
print(f"[B] tests per contributor={K}; fraction with a 'significant' null result: empirical={emp:.3f}, analytical={ana:.3f}")

# ---- Exploit C: OR gate lets expert review replace the lab stage ----
passes_without_lab = literal_gate(reproducible, lab_confirmed=False, expert_review=True)
print(f"[C] gate(stage1=cherry-picked null, lab=False, expert=True) -> {passes_without_lab}")
print(f"[C] gate with lab=False, expert=False -> {literal_gate(reproducible, False, False)}")

assert reproducible
assert abs(hits / fresh - 0.05) < 0.02
assert emp > 0.9
assert passes_without_lab is True
print("PROOF: a pure-noise claim passes stage 1 deterministically, with no lab confirmation, under the criteria as written.")
