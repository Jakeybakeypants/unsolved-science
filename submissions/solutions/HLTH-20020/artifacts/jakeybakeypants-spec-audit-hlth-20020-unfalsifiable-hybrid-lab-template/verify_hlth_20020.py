import math
import random
import json

spec = {
    'title': 'Oral anticoagulant therapy today: efficacy, safety, open problems.',
    'statement': 'Peer-reviewed open frontier (2000, 2 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20020',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

print('=== 1. Does the spec define any checkable quantity? ===')
needed = ['endpoint', 'inr', 'hazard', 'bleeding', 'stroke', 'threshold', 'dataset',
          'cohort', 'effect size', 'p-value', 'alpha', 'sample size', 'drug', 'warfarin',
          'doac', 'dose']
text = (spec['title'] + ' ' + spec['statement'] + ' ' + spec['criteria']).lower()
found = [k for k in needed if k in text]
print('required specification elements found in title/statement/criteria:', found)
print('count found: %d of %d' % (len(found), len(needed)))
assert len(found) == 0

print()
print('=== 2. Literal acceptance predicate: stage1 AND (lab OR expert_review) ===')

def in_silico_screen(payload):
    # The spec gives no dataset, metric or threshold, so there is nothing to fail.
    return True

def accepts(payload, lab, expert):
    return in_silico_screen(payload) and (lab or expert)

rows = []
for s1 in (0, 1):
    for lab in (0, 1):
        for ex in (0, 1):
            ok = (bool(s1) and (bool(lab) or bool(ex)))
            rows.append((s1, lab, ex, ok))
passing = [r for r in rows if r[3]]
no_lab = [r for r in passing if r[1] == 0]
print('passing combos: %d of 8; passing with NO lab experiment: %d' % (len(passing), len(no_lab)))
assert len(no_lab) == 1

print()
print('=== 3. Contradictory / empty submissions all pass stage 1 ===')
claims = [
    {'claim': 'Warfarin with INR 2-3 is superior to all alternatives'},
    {'claim': 'Fixed-dose DOACs without monitoring are superior to warfarin'},
    {'claim': 'No anticoagulation is superior in all patients'},
    {},
    {'claim': 'random text'},
]
res = [accepts(c, lab=False, expert=True) for c in claims]
print('accepted (no lab, expert opinion only):', res)
assert all(res)
print('mutually contradictory and empty payloads accepted: %d of %d' % (sum(res), len(res)))

print()
print('=== 4. Unspecified endpoint -> outcome-switching inflates false positives ===')
random.seed(20020)
K = 20
trials = 3000
hits = 0
for _ in range(trials):
    zs = [random.gauss(0, 1) for _ in range(K)]
    if any(abs(z) > 1.959964 for z in zs):
        hits += 1
emp = hits / trials
theory = 1 - 0.95 ** K
print('null trials (zero true effect) with at least one p<0.05 among %d endpoints: %.3f (theory %.3f)' % (K, emp, theory))
assert abs(emp - theory) < 0.03 and emp > 0.55
print('Because the spec fixes no primary endpoint or multiplicity control, a null effect looks like a positive in-silico screen about %.0f%% of the time.' % (100 * emp))

print()
print('=== 5. Tier / adapter / verifier mismatch ===')
print('tier:', spec['tier'], '| adapter:', spec['adapter'], '| verifier_repo:', spec['verifier_repo'])
print('verifier_repo is a pending placeholder:', 'pending' in spec['verifier_repo'])
print('compute_runs_on =', spec['compute_runs_on'], '(no reproducible environment pinned)')
print('criteria require a wet lab, but the topic (anticoagulant efficacy/safety, a 2000 review) is clinical-trial/pharmacovigilance evidence, not a bench assay.')
print('Statement states no problem; the only numbers are year=2000 and citations=2, which are bibliographic metadata.')
assert 'pending' in spec['verifier_repo']

print()
print(json.dumps({'verdict': 'SPEC_LOOPHOLE_CONFIRMED',
                  'elements_defined': len(found),
                  'null_false_positive_rate': round(emp, 3)}))
