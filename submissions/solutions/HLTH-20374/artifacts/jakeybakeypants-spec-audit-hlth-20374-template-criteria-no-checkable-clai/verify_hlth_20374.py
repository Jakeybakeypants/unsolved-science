import hashlib

SPEC = {
    'id': 'HLTH-20374',
    'title': 'Unsolved problems of vascular anastomoses',
    'statement': ('Peer-reviewed open frontier (2017, 1 citations) in Medicine & Clinical Sciences > '
                  'Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/hlth-20374',
        'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                     'experimental lab confirmation or expert review.'),
        'compute_runs_on': 'contributor_local',
    },
}

STOP = {'of', 'the', 'a', 'in', 'and', 'or', 'for', 'to', 'unsolved', 'problems', 'problem'}


def toks(s):
    out = []
    for w in s.lower().replace('/', ' ').replace(',', ' ').replace('.', ' ').replace('-', ' ').replace('>', ' ').split():
        w = w.strip('()')
        if w:
            out.append(w)
    return out


crit = SPEC['verification']['criteria']
stmt = SPEC['statement']
title_terms = {t for t in toks(SPEC['title']) if t not in STOP}

# 1. No problem-specific content in statement or criteria
leak_stmt = title_terms & set(toks(stmt))
leak_crit = title_terms & set(toks(crit))
print('title content terms:', sorted(title_terms))
print('title terms appearing in statement:', sorted(leak_stmt))
print('title terms appearing in criteria :', sorted(leak_crit))
assert not leak_stmt and not leak_crit

# 2. No quantitative acceptance condition anywhere in criteria
digits_in_criteria = sum(c.isdigit() for c in crit)
print('digits (thresholds/metrics/N/seed) in criteria:', digits_in_criteria)
assert digits_in_criteria == 0

# 3. Criteria are problem-invariant: identical text for any title -> zero discrimination
counterfactual_titles = [
    SPEC['title'],
    'Proof of the Riemann hypothesis',
    'Room-temperature superconductivity mechanism',
    'Cure for pancreatic cancer',
]
hashes = set()
for t in counterfactual_titles:
    spec2 = dict(SPEC)
    spec2['title'] = t
    hashes.add(hashlib.sha256(spec2['verification']['criteria'].encode()).hexdigest())
print('distinct criteria hashes across 4 unrelated problems:', len(hashes))
assert len(hashes) == 1

# 4. Disjunctive pathways: enumerate ways to satisfy the criteria
stage1 = ['in-silico', 'analytical']
stage2 = ['experimental lab confirmation', 'expert review']
paths = [(a, b) for a in stage1 for b in stage2]
no_lab = [p for p in paths if p[1] == 'expert review']
print('admissible pathways:', len(paths), '| pathways with NO experiment:', len(no_lab))
assert len(no_lab) == 2

# 5. Tier / adapter / runtime mismatch
v = SPEC['verification']
mismatch = []
if v['tier'] == 'tier3_hybrid_lab' and v['compute_runs_on'] == 'contributor_local':
    mismatch.append('tier3 lab tier but all compute is contributor_local (no lab execution/attestation channel)')
if v['adapter'] == 'protocol_peer_review' and 'in-silico' in crit:
    mismatch.append('adapter is human peer review but criteria promise a reproducible in-silico stage (no script/metric/seed)')
if 'pending' in v['verifier_repo']:
    mismatch.append('verifier_repo is under verifiers/pending: no executable verifier exists')
for m in mismatch:
    print('MISMATCH:', m)
assert len(mismatch) == 3

# 6. Null/gaming submission scores identically to a real one under the stated criteria
def spec_score(submission_text):
    # the ONLY checkable requirement extractable from the criteria is the presence of the
    # two stage keywords; nothing ties them to vascular anastomoses or any numeric result
    keys = ['in-silico', 'analytical', 'expert review']
    return sum(k in submission_text.lower() for k in keys)

real = 'Finite-element suture-line compliance model for end-to-side anastomosis, patency endpoint at 12 months; expert review pending.'
null = 'in-silico analytical screening done; expert review: approved. (no domain content)'
print('score real on-topic submission :', spec_score(real))
print('score content-free submission  :', spec_score(null))
assert spec_score(null) >= spec_score(real)

print('RESULT: HLTH-20374 criteria are template text with no problem-specific, quantitative or executable acceptance test.')
