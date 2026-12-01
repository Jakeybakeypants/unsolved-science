import json
from math import comb

verification = {
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20340',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}
statement = 'Peer-reviewed open frontier (2023, 14 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
title = 'Fit for solving the grand challenges? From organization design choices to ecosystem solutions'
domain = 'Social Sciences'

crit = verification['criteria'].lower()
results = {}

# ---- Check 1: criteria contain no measurable observable, threshold or pass rule ----
has_digit = any(ch.isdigit() for ch in crit)
threshold_words = ['threshold', 'tolerance', 'metric', 'score', 'p-value', 'effect size', 'accuracy', 'error', 'baseline', 'fail', 'pass', 'rubric', 'sample', 'n=']
found = [w for w in threshold_words if w in crit]
print('[1] digits in criteria:', has_digit, '| threshold/metric vocabulary found:', found)
results['no_quantitative_acceptance_rule'] = (not has_digit) and not found

# statement never poses a problem, and never operationalizes the title's 'fit'
stmt = statement.lower()
has_question = '?' in statement
shared = [w for w in ['fit', 'grand challenge', 'ecosystem', 'organization design'] if w in stmt]
print('[1b] statement has an actual question/target:', has_question, '| title concepts present in statement:', shared)
results['statement_has_no_problem'] = (not has_question) and not shared

# ---- Check 2: stage-2 is an OR, so the lab arm is optional (tier/verifier mismatch) ----
print('[2] stage-2 truth table (lab_confirmation OR expert_review):')
pass_without_lab = 0
for lab in (False, True):
    for review in (False, True):
        s2 = lab or review
        print('     lab=%-5s review=%-5s -> stage2 pass=%s' % (lab, review, s2))
        if s2 and not lab:
            pass_without_lab += 1
print('     passing combos with NO lab experiment:', pass_without_lab)
results['lab_arm_optional'] = pass_without_lab >= 1
print('     domain is', domain, '- organizational behavior has no wet-lab assay, yet tier is', verification['tier'])
print('     verifier_repo is a pending placeholder:', verification['verifier_repo'].startswith('verifiers/pending'))
results['placeholder_verifier'] = verification['verifier_repo'].startswith('verifiers/pending')

# ---- Check 3: stage-1 'reproducible screening' is satisfied by contradictory constants ----
def screen_a(design):
    return {'fit': 0.93, 'verdict': 'design fits ecosystem solutions'}

def screen_b(design):
    return {'fit': 0.07, 'verdict': 'design does NOT fit ecosystem solutions'}

designs = [{'centralization': c, 'ecosystem_size': n} for c in (0.1, 0.5, 0.9) for n in (3, 30, 300)]

def reproducible(fn):
    return all(json.dumps(fn(d), sort_keys=True) == json.dumps(fn(d), sort_keys=True) for d in designs for _ in range(100))

ra, rb = reproducible(screen_a), reproducible(screen_b)
constant_a = len({json.dumps(screen_a(d)) for d in designs}) == 1
constant_b = len({json.dumps(screen_b(d)) for d in designs}) == 1
contradict = screen_a(designs[0])['fit'] != screen_b(designs[0])['fit']
print('[3] hard-coded screen A reproducible=%s input-independent=%s; screen B reproducible=%s input-independent=%s; contradictory conclusions=%s' % (ra, constant_a, rb, constant_b, contradict))
results['constant_screen_passes_stage1'] = ra and rb and constant_a and constant_b and contradict

# ---- Check 4: unspecified expert-review aggregation rule => outcome set by verifier choice ----
def p_accept(p, k, n):
    return sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))

n = 3
print('[4] acceptance probability of the SAME submission under rules the criteria leave unspecified (3 reviewers):')
max_spread = 0.0
for p in (0.2, 0.5, 0.8):
    any1 = p_accept(p, 1, n)
    maj = p_accept(p, 2, n)
    unan = p_accept(p, 3, n)
    spread = any1 - unan
    max_spread = max(max_spread, spread)
    print('     per-reviewer accept p=%.1f: any-1=%.3f majority=%.3f unanimous=%.3f spread=%.3f' % (p, any1, maj, unan, spread))
results['aggregation_rule_unspecified_spread'] = max_spread > 0.5
print('     max spread between admissible readings: %.3f' % max_spread)

print('SUMMARY:', json.dumps(results, sort_keys=True))
assert all(results.values()), 'unexpected: some check failed'
print('PROOF OK: criteria are vacuous - no observable, no threshold, optional lab arm, no aggregation rule, placeholder verifier.')
