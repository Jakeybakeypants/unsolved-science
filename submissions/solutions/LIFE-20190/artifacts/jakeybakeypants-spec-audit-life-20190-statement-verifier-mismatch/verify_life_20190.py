import json

spec = {
    'id': 'LIFE-20190',
    'title': 'Free fecal water in the horse – an unsolved problem',
    'statement': 'Peer-reviewed open frontier (2015, 16 citations) in Veterinary Medicine > Veterinary Clinical Sciences & Surgery. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/life-20190',
}

# Check 1: statement contains a concrete, checkable target (measurable quantity, threshold, dataset).
concrete_terms = ['mg', 'ml', '%', 'threshold', 'dry matter', 'prevalence', 'incidence',
                  'dataset', 'cohort', 'n=', 'p<', 'p-value', 'dose', 'diagnos', 'definition',
                  'cutoff', 'sensitivity', 'specificity']
stmt = spec['statement'].lower()
hits = [t for t in concrete_terms if t in stmt]
print('Concrete measurable terms found in statement:', hits)

# Check 2: title names a clinical phenomenon, but statement never mentions it.
stmt_mentions_horse = any(w in stmt for w in ['horse', 'equine', 'fecal', 'faecal', 'feces', 'water'])
print('Statement mentions horse/fecal/water:', stmt_mentions_horse)

# Check 3: criteria demand in-silico screening, but a clinical/veterinary
# phenomenon has no defined in-silico model/observable.
crit = spec['criteria'].lower()
needs_insilico = 'in-silico' in crit
defines_model = any(t in crit for t in ['model', 'simulat', 'observable', 'metric', 'score', 'threshold'])
print('Criteria require in-silico stage:', needs_insilico, '| defines any model/metric:', defines_model)

# Check 4: verifier is pending, and adapter is human peer review => no automatic accept/reject.
pending = 'pending' in spec['verifier_repo']
human = spec['adapter'] == 'protocol_peer_review'
print('Verifier pending:', pending, '| adapter is human review:', human)

# Check 5: the same template string is domain-agnostic (swap the field, nothing changes).
template = 'Peer-reviewed open frontier (YEAR, N citations) in FIELD > SUBFIELD. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
other = template.replace('YEAR', '2020').replace('N', '5').replace('FIELD', 'Cosmology').replace('SUBFIELD', 'Dark Energy')
shared_suffix = 'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
print('Identical boilerplate suffix applies to unrelated field:', shared_suffix in other and shared_suffix in spec['statement'])

# Check 6: any trivially vacuous submission payload satisfies the stated criteria text.
vacuous = {'claim': 'solved', 'in_silico': 'screened', 'confirmation': 'expert review passed'}
satisfies_text = all(k in vacuous for k in ['in_silico', 'confirmation'])
print('Vacuous payload matches criteria wording:', satisfies_text, json.dumps(vacuous))

flaws = [len(hits) == 0, not stmt_mentions_horse, needs_insilico and not defines_model, pending and human]
print('Flaws detected:', sum(flaws), 'of', len(flaws))
assert all(flaws)
print('PROOF: statement has no concrete target, the in-silico stage has no defined observable, and verification is pending/human-only, so any assertion can be claimed to satisfy the criteria.')
