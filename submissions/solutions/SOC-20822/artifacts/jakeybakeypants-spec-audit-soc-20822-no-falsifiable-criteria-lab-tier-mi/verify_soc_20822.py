import string

SPEC = {
    'id': 'SOC-20822',
    'title': 'Open questions with collective rights of the employees in light of current amendments in labour legislation',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': 'Peer-reviewed open frontier (2014, 0 citations) in Business & Management \u203a Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20822',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}


def tokens(s):
    tbl = str.maketrans({c: ' ' for c in string.punctuation + '\u203a'})
    return [w for w in s.lower().translate(tbl).split() if len(w) > 3]


print('=== Check 1: statement carries no information about the title problem ===')
stop = {'open'}
t = set(tokens(SPEC['title'])) - stop
s = set(tokens(SPEC['statement']))
overlap = t & s
print('title content tokens   :', sorted(t))
print('shared with statement  :', sorted(overlap))
print('overlap count          :', len(overlap))
# statement only restates catalog taxonomy, not the labour-law question
assert len(overlap) == 0

print()
print('=== Check 2: criteria contain zero quantitative / falsifiable elements ===')
crit = SPEC['criteria']
digits = sum(ch.isdigit() for ch in crit)
metric_words = ['threshold', 'error', 'p-value', 'accuracy', 'dataset', 'jurisdiction',
                'statute', 'sample', 'effect size', 'score', 'tolerance', 'reviewer', 'quorum']
found = [w for w in metric_words if w in crit.lower()]
print('digits in criteria        :', digits)
print('metric/jurisdiction terms :', found)
print('lab/expert disjunction    :', ' or expert review' in crit)
assert digits == 0 and not found

print()
print('=== Check 3: tier/adapter/domain mismatch + missing verifier ===')
print('tier requires lab stage   :', 'lab' in SPEC['tier'])
print('domain / subfield         :', SPEC['domain'], '/', SPEC['subfield'])
print('verifier_repo is pending  :', 'pending' in SPEC['verifier_repo'])
print('compute_runs_on           :', SPEC['compute_runs_on'], '(self-attested, no fixed seed/data)')
assert 'pending' in SPEC['verifier_repo']

print()
print('=== Check 4: the only mechanically checkable reading of the spec accepts anything ===')


def literal_verifier(sub):
    # The only checkable content of the criteria: a stage-1 'screening' artefact and
    # a stage-2 'lab or expert review' artefact exist. No threshold, reviewer
    # qualification, jurisdiction, statute version or dataset is specified.
    s1 = str(sub.get('stage1_screening', '')).strip()
    s2 = str(sub.get('stage2_review', '')).strip()
    return bool(s1) and bool(s2)


subs = {
    'A_amendments_strengthen_rights': {'stage1_screening': 'Amendments expand collective bargaining coverage in jurisdiction X.',
                                       'stage2_review': 'Reviewed by self (author).'},
    'B_amendments_weaken_rights': {'stage1_screening': 'Amendments erode collective bargaining coverage in jurisdiction Y.',
                                   'stage2_review': 'Reviewed by self (author).'},
    'C_gibberish': {'stage1_screening': 'lorem ipsum', 'stage2_review': 'dolor sit'},
    'D_one_char': {'stage1_screening': 'x', 'stage2_review': 'y'},
    'E_empty_review': {'stage1_screening': 'real analysis', 'stage2_review': ''},
}
results = {k: literal_verifier(v) for k, v in subs.items()}
for k, v in results.items():
    print(f'{k:36s} -> accepted={v}')

accepted = [k for k, v in results.items() if v]
print('accepted count:', len(accepted), 'of', len(subs))
# Directly contradictory claims (A vs B), gibberish and 1-char content all pass;
# only a literally missing field fails. The spec cannot distinguish truth from noise.
assert results['A_amendments_strengthen_rights'] and results['B_amendments_weaken_rights']
assert results['C_gibberish'] and results['D_one_char'] and not results['E_empty_review']

print()
print('PROOF: SOC-20822 has 0 title-specific tokens in its statement, 0 quantitative acceptance')
print('elements, an optional lab/expert OR-branch with no reviewer definition, a pending verifier,')
print('and contradictory/gibberish submissions are all accepted under the only checkable reading.')
