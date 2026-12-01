import math
import random

# Stdlib-only demonstration (no numpy/scipy needed).
# HLTH-20719: tier3_hybrid_lab / protocol_peer_review. The spec defines no primary
# endpoint, no estimand, no effect size, no multiplicity rule, no seed policy, and
# stage 2 is 'experimental lab confirmation OR expert review'.

def p_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2.0))

def endpoint_p(rng, n):
    # Null: LIFU arm and sham arm drawn from the SAME N(0,1) distribution.
    # Known-variance z-test, so the p-value is exact under the null.
    a = sum(rng.gauss(0, 1) for _ in range(n)) / n
    b = sum(rng.gauss(0, 1) for _ in range(n)) / n
    z = (a - b) / math.sqrt(2.0 / n)
    return p_two_sided(z)

N_PER_ARM = 50
K = 12  # unregistered candidate OUD endpoints: craving VAS, urine tox, withdrawal scale, retention, etc.
TRIALS = 1500

rng = random.Random(20719)

single_hits = 0
best_of_k_hits = 0
for _ in range(TRIALS):
    ps = [endpoint_p(rng, N_PER_ARM) for _ in range(K)]
    if ps[0] < 0.05:
        single_hits += 1
    if min(ps) < 0.05:
        best_of_k_hits += 1

fpr_single = single_hits / TRIALS
fpr_best = best_of_k_hits / TRIALS
print('Null LIFU-vs-sham simulation (true effect = 0 on every endpoint)')
print('  n/arm=%d, endpoints K=%d, trials=%d' % (N_PER_ARM, K, TRIALS))
print('  False-positive rate, ONE pre-specified endpoint : %.3f (nominal 0.05)' % fpr_single)
print('  False-positive rate, best-of-%d endpoint choice  : %.3f (theory %.3f)' % (K, fpr_best, 1 - 0.95 ** K))

# Seed-fixing exploit: the spec does not forbid contributor-local fixed seeds, so a
# deterministic, 'reproducible' stage-1 in-silico result can be manufactured from pure null data.
TARGET_P = 0.001
found = None
for seed in range(1, 20001):
    r = random.Random(seed)
    ps = [endpoint_p(r, N_PER_ARM) for _ in range(K)]
    j = min(range(K), key=lambda i: ps[i])
    if ps[j] < TARGET_P:
        found = (seed, j, ps[j])
        break

assert found is not None
seed, j, pmin = found
# Rerun with the same seed to show bit-for-bit reproducibility of the null 'effect'.
r = random.Random(seed)
ps2 = [endpoint_p(r, N_PER_ARM) for _ in range(K)]
repro_ok = abs(min(ps2) - pmin) < 1e-15
print('  Seed search: seed=%d gives endpoint #%d p=%.2e on pure-null data; rerun identical: %s' % (seed, j, pmin, repro_ok))

# Logical flaw in the acceptance rule: 'confirmation OR expert review'.
def accepts(stage1_in_silico, lab_confirmation, expert_review):
    return stage1_in_silico and (lab_confirmation or expert_review)

print('  Accept with NO lab data, only expert sign-off: %s' % accepts(True, False, True))
print('  Reject real lab-refuted result is NOT guaranteed: lab=False, expert=True ->', accepts(True, False, True))

assert repro_ok
assert fpr_best > 0.35 and fpr_single < 0.09
assert accepts(True, False, True)
print('PROOF: unspecified endpoint/seed/multiplicity + OR-clause let a null LIFU-OUD claim pass the spec.')
