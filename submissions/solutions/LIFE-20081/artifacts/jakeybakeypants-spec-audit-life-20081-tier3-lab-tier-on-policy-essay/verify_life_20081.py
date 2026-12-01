import json

spec = {
    'id': 'LIFE-20081',
    'title': 'To meet grand challenges, agricultural scientists must engage in the politics of constructive collective action',
    'domain': 'Life Sciences',
    'subfield': 'Ecology',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (2020, 24 citations) in Biology > Ecology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}

# Check 1: title is a normative policy/advocacy claim (modal 'must', politics, collective action)
policy_terms = ['must', 'politics', 'collective action', 'engage']
title_l = spec['title'].lower()
policy_hits = [t for t in policy_terms if t in title_l]

# Check 2: title/statement contain no testable scientific quantity or lab-measurable term
lab_terms = ['assay', 'gene', 'protein', 'cell', 'yield', 'concentration', 'mutation',
             'species', 'population', 'soil', 'enzyme', 'dose', 'sample', 'measure']
text = (spec['title'] + ' ' + spec['statement']).lower()
lab_hits = [t for t in lab_terms if t in text]

# Check 3: criteria demand in-silico screening AND wet-lab confirmation
crit = spec['criteria'].lower()
needs_insilico = 'in-silico' in crit
needs_lab = 'experimental lab' in crit

# Check 4: no observable, threshold, dataset or acceptance metric is defined anywhere
metric_terms = ['threshold', 'metric', 'dataset', 'p-value', 'error', 'tolerance', 'baseline', 'score']
metric_hits = [t for t in metric_terms if t in (text + ' ' + crit)]

# Check 5: 'or expert review' makes the lab branch optional, so an essay passes
or_escape = 'or expert review' in crit

# Check 6: a trivial empty-content submission under the peer-review adapter
# Gate modelled from the criteria: lab confirmation OR expert review suffices.
def gate(sub):
    lab_ok = sub.get('lab_data') is not None
    review_ok = sub.get('expert_review_signed', False)
    return lab_ok or review_ok

essay = {'text': 'Scientists should organise collectively.', 'expert_review_signed': True}
empty = {}
essay_pass = gate(essay)
empty_pass = gate(empty)

print('policy terms in title:', policy_hits)
print('lab-measurable terms present:', lab_hits)
print('criteria require in-silico:', needs_insilico, '| lab:', needs_lab)
print('metric terms defined:', metric_hits)
print("'or expert review' escape hatch:", or_escape)
print('zero-science essay passes gate:', essay_pass)
print('empty submission passes gate:', empty_pass)

assert len(policy_hits) >= 2
assert lab_hits == []
assert needs_insilico and needs_lab
assert metric_hits == []
assert or_escape
assert essay_pass is True and empty_pass is False
print(json.dumps({'tier3_on_normative_policy_claim': True,
                  'no_observable_or_metric': True,
                  'expert_review_escape': True}))
print('PROOF OK')
