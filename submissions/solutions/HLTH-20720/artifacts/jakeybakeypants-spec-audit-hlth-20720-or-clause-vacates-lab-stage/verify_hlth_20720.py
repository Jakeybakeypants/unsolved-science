import math
import random

# Stdlib-only demonstration (no numpy needed).
# HLTH-20720 verification.criteria: 'Two-stage validation: reproducible in-silico /
# analytical screening followed by experimental lab confirmation or expert review.'
# adapter=protocol_peer_review, tier=tier3_hybrid_lab, verifier_repo=verifiers/pending/hlth-20720

def norm_p(z):
    return math.erfc(abs(z) / math.sqrt(2.0))

print('=== Part 1: the OR clause makes the lab stage non-binding ===')

def spec_passes(stage1_reproducible, lab_confirmation, expert_review):
    # literal reading of the criteria string
    return stage1_reproducible and (lab_confirmation or expert_review)

rows = []
for lab in (False, True):
    for exp in (False, True):
        rows.append((lab, exp, spec_passes(True, lab, exp)))
for lab, exp, ok in rows:
    print('  lab=%-5s expert_review=%-5s -> PASS=%s' % (lab, exp, ok))
assert spec_passes(True, False, True), 'expected pass without any lab work'
print('  => A purely computational claim with a reviewer sign-off passes; the tier3_hybrid_lab')
print('     wet/clinical stage is never required.')

print()
print('=== Part 2: stage 1 has no fixed observable/threshold -> forking-paths pass rate ===')
# The spec names no endpoint (HbA1c, weight, HOMA-IR, ALT, hepatic fat, ...), no dataset, no
# effect-size or alpha threshold. Under a TRUE NULL (duodenal ablation has zero effect on all
# endpoints), an auditor/submitter may report whichever endpoint 'screens' well.
K = 20          # candidate endpoints/subgroups the submitter may choose from
TRIALS = 3000
ALPHA = 0.05
rng = random.Random(12345)
hits_single = 0
hits_any = 0
for _ in range(TRIALS):
    ps = [norm_p(rng.gauss(0.0, 1.0)) for _ in range(K)]  # null z-statistics
    if ps[0] < ALPHA:
        hits_single += 1
    if min(ps) < ALPHA:
        hits_any += 1
fs = hits_single / TRIALS
fa = hits_any / TRIALS
expected = 1 - (1 - ALPHA) ** K
print('  null world, alpha=%.2f, K=%d endpoints, %d simulated studies' % (ALPHA, K, TRIALS))
print('  pre-specified single endpoint false-pass rate : %.3f' % fs)
print('  free choice among K endpoints false-pass rate : %.3f (theory %.3f)' % (fa, expected))
assert fa > 0.55 and fs < 0.08

print()
print('=== Part 3: fixed-seed overfitting satisfies "reproducible" ===')
# One fixed, pre-declared analysis on pure null data; only the RNG seed is free.
def analysis(seed):
    r = random.Random(seed)
    z = r.gauss(0.0, 1.0)   # null effect z-statistic
    return norm_p(z)

found = None
for s in range(200000):
    if analysis(s) < 0.001:
        found = s
        break
assert found is not None
p1 = analysis(found)
p2 = analysis(found)
print('  seed %d yields p=%.5f on a true-null effect' % (found, p1))
print('  re-run with same seed gives identical p=%.5f -> bitwise reproducible: %s' % (p2, p1 == p2))
assert p1 == p2 and p1 < 0.001
print('  => "reproducible in-silico screening" is satisfied by a cherry-picked seed; the spec')
print('     requires no seed pre-registration, held-out data, or multiplicity correction.')

print()
print('=== Part 4: no machine-checkable contract ===')
spec = {
    'verifier_repo': 'verifiers/pending/hlth-20720',
    'adapter': 'protocol_peer_review',
    'statement_names_concrete_problem': False,
    'criteria_names_endpoint_or_threshold': False,
    'compute_runs_on': 'contributor_local',
}
print('  ' + str(spec))
print('  verifier is pending, criteria is a generic template, compute is contributor-local')
print('  => pass/fail is entirely reviewer discretion; outcome is not objectively determined.')
print()
print('RESULT: loophole confirmed (OR-clause bypass + unspecified endpoint/threshold + seed cherry-picking).')
