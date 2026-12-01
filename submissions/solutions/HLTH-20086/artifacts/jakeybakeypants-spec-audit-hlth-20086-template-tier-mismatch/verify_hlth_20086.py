import json

spec = {
    'title': 'Grand Challenges in School Social Work: Collaboration and Constraint in School Social Workers’ Sexuality Support for Children with Disabilities',
    'subfield': 'Pediatrics',
    'statement': 'Peer-reviewed open frontier (2017, 29 citations) in Medicine & Clinical Sciences › Pediatrics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/hlth-20086',
}

# 1. Title concepts vs. subfield: the paper is about school social work practice.
title = spec['title'].lower()
social_terms = ['social work', 'school', 'collaboration', 'constraint']
clinical_terms = ['pediatric', 'clinical', 'patient', 'disease', 'treatment', 'dose']
sw_hits = sum(t in title for t in social_terms)
clin_hits = sum(t in title for t in clinical_terms)
print('title social-work term hits:', sw_hits, '| clinical term hits:', clin_hits)

# 2. Statement carries zero problem content: no measurable quantity, target, or threshold.
stmt = spec['statement']
problem_words = ['minimi', 'maximi', 'estimate', 'prove', 'threshold', 'rate', 'odds', 'effect', 'sample', 'p-value', 'score', 'between', 'sexual', 'disabilit']
print('problem-content words in statement:', [w for w in problem_words if w in stmt.lower()])
print('digits in statement (year/citations only):', ''.join(c for c in stmt if c.isdigit()))

# 3. Criteria: stage 1 and stage 2 are joined by OR, so stage 2 (lab) is skippable.
crit = spec['criteria'].lower()
stage2 = crit.split('followed by')[1]
print('stage-2 text:', stage2.strip())
print('stage 2 is disjunctive (lab OR expert review):', ' or ' in stage2)
print('lab-confirmable object exists (assay/cell/animal/cohort/survey instrument named):',
      any(w in crit for w in ['assay', 'cell', 'animal', 'cohort', 'survey', 'instrument']))

# 4. Toy model of the adapter as specified: no schema, threshold, or ground truth,
# so accept/reject cannot depend on the payload content.
def spec_defined_verifier(payload):
    required_fields = []   # criteria define none
    thresholds = {}        # criteria define none
    ok = all(f in payload for f in required_fields)
    ok = ok and all(payload.get(k, 0) >= v for k, v in thresholds.items())
    return ok

payloads = [
    {},
    {'claim': 'school social workers should support sexuality education for children with disabilities'},
    {'claim': 'the moon is made of cheese'},
    {'claim': 'ibuprofen cures influenza', 'effect_size': -99},
]
results = [spec_defined_verifier(p) for p in payloads]
print('accepted by spec-defined verifier:', sum(results), 'of', len(payloads))
print('verifier_repo status:', spec['verifier_repo'], '(pending: no executable verifier)')

assert sw_hits >= 3 and clin_hits == 0
assert all(results)
assert 'in-silico' in crit and 'lab' in crit
print('PROOF: qualitative social-work topic is filed under Pediatrics and tier3 hybrid-lab, the criteria cannot discriminate any payloads (4/4 accepted, including nonsense), and the lab stage is optional.')
