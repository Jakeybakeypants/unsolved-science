import math
import random

# Verbatim relevant fields of the HLTH-20327 spec
SPEC = {
    'title': 'Arterial hypertension and body weight: the solved and unsolved problems',
    'statement': 'Peer-reviewed open frontier (2005, 4 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== PART 1: the spec contains no checkable quantity ===')
text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
required_elements = ['threshold', 'endpoint', 'effect size', 'mmhg', 'bmi', 'systolic',
                     'sample size', 'cohort', 'population', 'p-value', 'confidence',
                     'pre-regist', 'hazard', 'odds', 'correlation', 'dataset']
missing = [k for k in required_elements if k not in text]
crit_digits = [c for c in SPEC['criteria'] if c.isdigit()]
print('criteria contains numeric thresholds:', len(crit_digits))
print('required elements missing: %d of %d' % (len(missing), len(required_elements)))
print('missing:', missing)
assert len(crit_digits) == 0
assert len(missing) == len(required_elements)

print()
print('=== PART 2: stage-2 is a disjunction that lets the lab stage be skipped ===')
# Literal reading: (in-silico OR analytical) AND (lab OR expert review)
def passes(insilico, analytical, lab, review):
    return (insilico or analytical) and (lab or review)

total = 0
pass_total = 0
pass_no_lab = 0
for i in (False, True):
    for a in (False, True):
        for l in (False, True):
            for r in (False, True):
                total += 1
                if passes(i, a, l, r):
                    pass_total += 1
                    if not l:
                        pass_no_lab += 1
print('combinations passing:', pass_total, 'of', total)
print('passing combinations with NO experimental lab confirmation:', pass_no_lab)
print('=> tier3_hybrid_lab can be satisfied by expert opinion alone:', passes(True, False, False, True))
assert pass_no_lab == 3
assert passes(False, True, False, True)

print()
print('=== PART 3: unspecified endpoint/subgroup lets null data pass the in-silico screen ===')
# No outcome, covariate, subgroup, adjustment set or multiplicity rule is specified.
# Simulate a world with ZERO true BMI-blood-pressure association, and a submitter
# who tries K analytic variants (subgroup x endpoint) and reports the best one.
random.seed(20327)
K = 20
N = 60
TRIALS = 400
ALPHA = 0.05

def pval_corr(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    r = sxy / math.sqrt(sxx * syy)
    r = max(min(r, 0.999999), -0.999999)
    z = math.atanh(r) * math.sqrt(n - 3)
    return math.erfc(abs(z) / math.sqrt(2.0))

hits_any = 0
hits_single = 0
hits_bonf = 0
for _ in range(TRIALS):
    ps = []
    for _k in range(K):
        x = [random.gauss(0, 1) for _ in range(N)]
        y = [random.gauss(0, 1) for _ in range(N)]
        ps.append(pval_corr(x, y))
    if min(ps) < ALPHA:
        hits_any += 1
    if ps[0] < ALPHA:
        hits_single += 1
    if min(ps) < ALPHA / K:
        hits_bonf += 1

rate_any = hits_any / TRIALS
rate_single = hits_single / TRIALS
rate_bonf = hits_bonf / TRIALS
theory = 1 - (1 - ALPHA) ** K
print('true effect = 0 in every variant; K = %d variants, n = %d each' % (K, N))
print('false-positive rate, one pre-specified endpoint : %.3f' % rate_single)
print('false-positive rate, best-of-%d variants        : %.3f (theory %.3f)' % (K, rate_any, theory))
print('false-positive rate, Bonferroni-corrected       : %.3f' % rate_bonf)
assert 0.50 < rate_any < 0.78
assert rate_single < 0.12
assert rate_any > 5 * max(rate_single, 0.01)

print()
print('RESULT: HLTH-20327 has no concrete problem, endpoint, effect size or multiplicity rule.')
print('Its stage-2 can be met by expert review alone, and a null-data best-of-%d screen' % K)
print('passes about %.0f%% of the time, so the pass/fail verdict is unfalsifiable and gameable.' % (100 * rate_any))
