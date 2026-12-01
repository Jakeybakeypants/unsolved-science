import json

spec = {
    'title': 'The Italian National Evaluation System: a quasi-project. Critical reflections and open questions',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': 'Peer-reviewed open frontier (2019, 0 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20799',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

text_all = (spec['title'] + ' ' + spec['statement'] + ' ' + spec['field'] + ' ' + spec['subfield']).lower()

# 1. Tier/domain mismatch: tier3_hybrid_lab needs an experimental lab stage.
lab_terms = ['assay', 'cell', 'patient', 'reagent', 'specimen', 'wet-lab', 'in vitro', 'in vivo',
             'sequenc', 'animal', 'mouse', 'clinical trial', 'culture', 'spectromet', 'compound', 'protein']
lab_hits = [t for t in lab_terms if t in text_all]
print('1. lab-relevant terms in title/statement/field:', len(lab_hits), lab_hits)

# 2. Missing quantitative acceptance parameters in the criteria.
crit = spec['criteria'].lower()
params = ['dataset', 'metric', 'threshold', 'baseline', 'seed', 'tolerance', 'p-value',
          'error', 'accuracy', 'sample size', 'effect size', 'inter-rater', 'rubric']
param_hits = [p for p in params if p in crit]
digits = sum(ch.isdigit() for ch in spec['criteria'])
print('2. acceptance parameters named in criteria: %d of %d; digits in criteria: %d' % (len(param_hits), len(params), digits))

# 3. Statement carries no problem content from the title.
stop = {'the', 'a', 'an', 'of', 'and', 'open', 'critical', 'reflections', 'questions'}
title_words = [w.strip('.,:').lower() for w in spec['title'].split()]
topical = sorted({w for w in title_words if w not in stop})
stmt_words = {w.strip('.,:()').lower() for w in spec['statement'].split()}
overlap = [w for w in topical if w in stmt_words]
print('3. topical title words:', topical)
print('   of these, appearing in the statement:', len(overlap), overlap)

# 4. Verifier is pending and the adapter is peer review, so the only checkable
#    clauses are self-attestable flags. Model the criteria literally.
print('4. verifier_repo:', spec['verifier_repo'], '| pending =', 'pending' in spec['verifier_repo'])

def literal_criteria_check(payload):
    # Only clauses stated in the criteria: an in-silico stage and a confirmation/review stage.
    s1 = bool(payload.get('in_silico_screening'))
    s2 = bool(payload.get('lab_confirmation') or payload.get('expert_review'))
    return s1 and s2

junk = {'in_silico_screening': 'done', 'expert_review': 'done'}
legit = {'in_silico_screening': 'coded 120 school self-evaluation reports', 'expert_review': 'two panel reviewers'}
empty_claim = {'in_silico_screening': 'x', 'lab_confirmation': 'x', 'note': 'unrelated to Italy or evaluation'}
res = [literal_criteria_check(p) for p in (junk, legit, empty_claim)]
print('   literal-criteria pass: junk=%s legit=%s unrelated=%s' % tuple(res))
print('   machine-decidable predicates separating them: 0')

assert len(lab_hits) == 0
assert len(param_hits) == 0 and digits == 0
assert len(overlap) == 0
assert all(res)
print('RESULT: tier3 lab requirement is inapplicable; no concrete problem, metric or threshold; any self-asserted payload satisfies the criteria as written.')
print(json.dumps({'lab_hits': len(lab_hits), 'param_hits': len(param_hits), 'topical_overlap': len(overlap), 'junk_passes': res[0]}))
