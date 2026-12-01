import math
import random

# Stdlib-only demonstration (no numpy needed).
# HLTH-20030 asks 'How to compel arteriovenous anastomoses work normally?'.
# It declares tier3_hybrid_lab / protocol_peer_review, verifier 'verifiers/pending/hlth-20030',
# and criteria 'in-silico screening followed by experimental lab confirmation OR expert review'.
# Missing: a definition of 'normally', a primary endpoint, an effect threshold, alpha, sample size,
# a seed policy, or a rule that stage 2 must be an actual lab result.

N = 20          # per-arm sample size
K = 12          # plausible candidate 'normal function' endpoints (flow, shunt fraction, skin temp, ...)
TRIALS = 2000
ALPHA = 0.05

def pval(a, b):
    # two-sided z-test, known sigma = 1
    d = sum(a) / len(a) - sum(b) / len(b)
    z = d / math.sqrt(2.0 / N)
    return math.erfc(abs(z) / math.sqrt(2.0))

def null_endpoint_p(rng):
    # intervention has EXACTLY ZERO effect: both arms drawn from the same N(0,1)
    a = [rng.gauss(0, 1) for _ in range(N)]
    b = [rng.gauss(0, 1) for _ in range(N)]
    return pval(a, b)

# A. Pre-registered single endpoint: false-pass rate is the nominal alpha.
rng = random.Random(12345)
single = sum(1 for _ in range(TRIALS) if null_endpoint_p(rng) < ALPHA) / TRIALS

# B. Endpoint left undefined, so the submitter picks the endpoint after seeing data
#    (any of K): a do-nothing intervention passes stage 1 far more often.
rng = random.Random(54321)
any_k = 0
for _ in range(TRIALS):
    if min(null_endpoint_p(rng) for _ in range(K)) < ALPHA:
        any_k += 1
any_k /= TRIALS
theory = 1 - (1 - ALPHA) ** K

# C. 'Reproducible' only means rerunning the same script/seed. Search seeds until a null
#    intervention 'passes' the single endpoint; the result is bit-identical on rerun.
def run_with_seed(s):
    return null_endpoint_p(random.Random(s))

winning_seed = None
for s in range(5000):
    if run_with_seed(s) < ALPHA:
        winning_seed = s
        break
p1 = run_with_seed(winning_seed)
p2 = run_with_seed(winning_seed)
reproducible = (p1 == p2)

# D. Stage-2 logic as literally written: 'lab confirmation OR expert review'.
def stage2(lab_confirmed, expert_approved):
    return lab_confirmed or expert_approved

def hybrid_lab_pass(stage1_pass, lab_confirmed, expert_approved):
    return stage1_pass and stage2(lab_confirmed, expert_approved)

null_pass = hybrid_lab_pass(p1 < ALPHA, lab_confirmed=False, expert_approved=True)

print('Part A: single pre-registered endpoint, null intervention pass rate = %.3f (alpha=%.2f)' % (single, ALPHA))
print('Part B: any-of-%d undefined endpoints, null intervention pass rate = %.3f (theory %.3f)' % (K, any_k, theory))
print('        inflation factor vs nominal = %.1fx' % (any_k / max(single, 1e-9)))
print('Part C: null intervention passes at seed %s with p=%.4f; rerun identical: %s' % (winning_seed, p1, reproducible))
print('Part D: zero-effect intervention + no wet lab + expert approval => tier3 pass = %s' % null_pass)

assert abs(single - ALPHA) < 0.02
assert any_k > 0.35 and abs(any_k - theory) < 0.06
assert winning_seed is not None and reproducible
assert null_pass is True
print('PROOF: with the spec as written, a zero-effect submission can satisfy stage 1 and the hybrid_lab tier without any wet-lab data.')
