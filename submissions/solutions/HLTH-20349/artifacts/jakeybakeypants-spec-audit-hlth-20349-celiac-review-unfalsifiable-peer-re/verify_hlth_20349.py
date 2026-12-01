import math
import random

spec = {
    'id': 'HLTH-20349',
    'title': 'Successes and unsolved problems in the study of celiac disease',
    'statement': 'Peer-reviewed open frontier (2016, 2 citations) in Medicine & Clinical Sciences > Gastroenterology & Hepatology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20349',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

print('=== HLTH-20349 spec audit ===')

# Check 1: statement has no concrete, testable target
nums = []
cur = ''
for ch in spec['statement']:
    if ch.isdigit():
        cur += ch
    else:
        if cur:
            nums.append(int(cur))
        cur = ''
if cur:
    nums.append(int(cur))
metric_words = ['threshold', 'auc', 'hazard', 'odds', 'p-value', 'sensitivity', 'specificity',
                'effect size', 'cohort', 'antibody', 'hla', 'gluten', 'tissue transglutaminase', 'ttg']
found = [w for w in metric_words if w in (spec['statement'] + spec['criteria']).lower()]
print('Numbers in statement (year/citations only):', nums)
print('Disease-specific or metric terms in statement+criteria:', found)
assert found == []

# Check 2: disjunctive stage 2
crit = spec['criteria'].lower()
assert ' or expert review' in crit
rows = []
for s1 in (False, True):
    for lab in (False, True):
        for expert in (False, True):
            passes = s1 and (lab or expert)
            rows.append((s1, lab, expert, passes))
no_lab_pass = [r for r in rows if r[3] and not r[1]]
print('Literal reading: pass = stage1 AND (lab OR expert).')
print('Passing combinations with NO wet-lab evidence:', len(no_lab_pass), 'of', sum(1 for r in rows if r[3]))
assert len(no_lab_pass) == 1
print('=> tier3_hybrid_lab can be satisfied without any lab experiment.')

# Check 3: verifier is pending, adapter is human peer review
print('verifier_repo:', spec['verifier_repo'], '| adapter:', spec['adapter'], '| compute:', spec['compute_runs_on'])
assert 'pending' in spec['verifier_repo']
print('=> no executable verifier, no schema, no thresholds; the tier is not machine-checkable.')

# Check 4: with no pre-specified hypothesis, a fixed-seed null screen passes
def min_p(rng, m, n, carrier=0.3):
    best = 1.0
    for _ in range(m):
        a = sum(1 for _ in range(n) if rng.random() < carrier)
        b = sum(1 for _ in range(n) if rng.random() < carrier)
        pool = (a + b) / (2.0 * n)
        se = math.sqrt(pool * (1 - pool) * 2.0 / n)
        if se == 0:
            continue
        z = (a / n - b / n) / se
        p = math.erfc(abs(z) / math.sqrt(2))
        best = min(best, p)
    return best

M, N, T = 40, 200, 100
rng = random.Random(12345)
mins = [min_p(rng, M, N) for _ in range(T)]
naive = sum(1 for p in mins if p < 0.05) / T
bonf = sum(1 for p in mins if p < 0.05 / M) / T
print('Null celiac-like screen (NO true association): %d features, %d cases/%d controls, %d trials' % (M, N, N, T))
print('Fraction of trials with a nominal hit (p<0.05): %.2f (theory %.2f)' % (naive, 1 - 0.95 ** M))
print('Fraction surviving Bonferroni: %.2f (nominal ~0.05)' % bonf)

# Reproducibility: same seed gives identical hits
rng2 = random.Random(12345)
mins2 = [min_p(rng2, M, N) for _ in range(T)]
assert mins == mins2
print('Re-run with same seed is bit-identical: the pure-noise hit is perfectly reproducible.')
assert naive > 0.75 and bonf < 0.15
print('Criteria require only reproducible in-silico screening and set no multiple-testing control, pre-registration, or effect threshold, so pure noise passes stage 1.')
print('RESULT: loophole confirmed.')
