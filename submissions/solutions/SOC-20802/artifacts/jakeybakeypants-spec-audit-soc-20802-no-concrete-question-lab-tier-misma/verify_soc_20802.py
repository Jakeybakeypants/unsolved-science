import json

SPEC = {
    'id': 'SOC-20802',
    'title': '[Sardegna] Civic uses in Sardinia after the most recent sentences of the Constitutional Court: Open questions and possible solutions',
    'domain': 'Social Sciences',
    'field': 'Political Science',
    'subfield': 'Public Administration & Policy',
    'statement': 'Peer-reviewed open frontier (2019, 0 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20802',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== SOC-20802 spec audit repro ===')

# Check 1: statement carries no information about the title (pure template).
def template(year, cites, field, subfield):
    return ('Peer-reviewed open frontier (%d, %d citations) in %s > %s. Ready for anti-loophole '
            'formalization, benchmarking, or verifiable breakthroughs.' % (year, cites, field, subfield))

rebuilt = template(2019, 0, SPEC['field'], SPEC['subfield'])
print('1) statement is reproduced exactly from metadata alone (no title/problem content):',
      rebuilt == SPEC['statement'])
title_words = set(w.lower().strip('[]:,.') for w in SPEC['title'].split() if len(w) > 4)
stmt_words = set(w.lower().strip('[]:,.>') for w in SPEC['statement'].split())
overlap = sorted(title_words & stmt_words)
print('   significant title words appearing in statement:', overlap)
assert rebuilt == SPEC['statement'] and not overlap

# Check 2: criteria contain zero quantitative / checkable predicates.
crit = SPEC['criteria']
digits = sum(ch.isdigit() for ch in crit)
quant_terms = [t for t in ('threshold', 'p<', 'error', 'accuracy', 'dataset', 'metric', 'score',
                           'tolerance', 'ground truth', 'baseline', 'seed') if t in crit.lower()]
print('2) digits in criteria:', digits, '| quantitative/metric terms:', quant_terms)
assert digits == 0 and not quant_terms

# Check 3: tier vs domain mismatch; stage 2 is a disjunction so lab is optional.
lab_domain_ok = SPEC['domain'] in ('Biology', 'Chemistry', 'Physics', 'Medicine', 'Materials Science')
stage2_disjunction = ' or expert review' in crit
print('3) domain admits wet-lab stage:', lab_domain_ok, '| stage 2 is lab OR expert review:', stage2_disjunction)
print('   (a legal/policy question about a Constitutional Court ruling has no in-silico model or lab assay)')
assert (not lab_domain_ok) and stage2_disjunction

# Check 4: verifier is a placeholder.
print('4) verifier_repo is pending placeholder:', 'pending' in SPEC['verifier_repo'])
assert 'pending' in SPEC['verifier_repo']

# Check 5: literal mock of the stated criteria cannot discriminate content.
def literal_verifier(payload):
    stage1 = bool(str(payload.get('in_silico_or_analytical_screening', '')).strip())
    stage2 = bool(str(payload.get('lab_confirmation', '')).strip()) or bool(str(payload.get('expert_review', '')).strip())
    return stage1 and stage2

submissions = {
    'claim_A_uses_survive': {'in_silico_or_analytical_screening': 'civic uses survive the ruling',
                             'expert_review': 'self-attested by the submitter'},
    'claim_B_uses_extinguished': {'in_silico_or_analytical_screening': 'civic uses are extinguished by the ruling',
                                  'expert_review': 'self-attested by the submitter'},
    'junk_text': {'in_silico_or_analytical_screening': 'x', 'expert_review': 'y'},
    'unrelated_topic': {'in_silico_or_analytical_screening': 'protein folding result',
                        'lab_confirmation': 'n/a'},
}
results = {k: literal_verifier(v) for k, v in submissions.items()}
for k, v in results.items():
    print('5) mock verdict', k, '->', 'PASS' if v else 'FAIL')
accepted = sum(results.values())
print('   accepted %d/%d, including mutually contradictory conclusions, junk, and off-topic content' % (accepted, len(results)))
assert accepted == len(results)

print(json.dumps({'defects': ['template statement with no concrete question',
                              'no quantitative acceptance criteria',
                              'tier3 lab stage inapplicable / optional via OR',
                              'verifier pending',
                              'self-attested expert review accepted']}, indent=1))
print('RESULT: specification admits contradictory/vacuous submissions; loophole confirmed.')
