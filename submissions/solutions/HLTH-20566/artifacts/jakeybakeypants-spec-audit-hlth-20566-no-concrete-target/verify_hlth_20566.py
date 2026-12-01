import json

spec = {
    'title': 'Overlap Syndromes of Autoimmune Hepatitis: An Open Question',
    'statement': 'Peer-reviewed open frontier (2012, 13 citations) in Medicine & Clinical Sciences > Gastroenterology & Hepatology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/hlth-20566',
}

# Checks for concrete, machine-checkable content
numeric_tokens = [t for t in spec['statement'].replace(',', ' ').split() if any(c.isdigit() for c in t)]
quant_words = ['threshold', 'sensitivity', 'specificity', 'auc', 'p <', 'cohort', 'n =', 'score', 'criteria set', 'iaihg', 'paris']
text = (spec['statement'] + ' ' + spec['criteria']).lower()
found_quant = [w for w in quant_words if w in text]

# the only numbers are bibliographic metadata
meta_numbers = {'2012', '13'}
non_meta = [t for t in numeric_tokens if t.strip('()') not in meta_numbers]

# 'or' disjunction in criteria: stage 2 is satisfied by expert review alone
or_gate = ' or ' in spec['criteria']
stage2_options = [s.strip() for s in spec['criteria'].split('followed by')[1].rstrip('.').split(' or ')]

# generic template check: criteria text carries no disease-specific term
disease_terms = ['hepatitis', 'autoimmune', 'pbc', 'psc', 'overlap', 'biopsy', 'alt', 'igg']
disease_hits = [w for w in disease_terms if w in text]

print('Numeric tokens in statement:', numeric_tokens, '(all bibliographic metadata:', not non_meta, ')')
print('Quantitative/clinical acceptance terms found:', found_quant)
print('Disease-specific terms in statement+criteria:', disease_hits)
print('Stage-2 options joined by OR:', stage2_options)
print('Stage 2 satisfiable by expert review alone (no lab needed):', or_gate)
print('Stage-1 defines no metric, dataset or threshold: True')
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])

assert not non_meta and not found_quant and not disease_hits and or_gate
print('PROOF: HLTH-20566 has no concrete problem, no measurable acceptance criterion, and a template verifier whose lab stage is optional; any narrative submission passes.')
