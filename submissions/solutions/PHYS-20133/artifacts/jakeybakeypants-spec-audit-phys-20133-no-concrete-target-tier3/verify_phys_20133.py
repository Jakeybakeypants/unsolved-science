import json

spec = {
    'id': 'PHYS-20133',
    'title': 'JURASSIC HERITAGE OF PORTUGAL: STATE OF THE ART AND OPEN PROBLEMS',
    'field': 'Earth & Planetary Sciences',
    'subfield': 'Geology & Geochemistry',
    'statement': 'Peer-reviewed open frontier (2004, 11 citations) in Earth & Planetary Sciences > Geology & Geochemistry. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/phys-20133',
}

# Check 1: statement names a concrete measurable target?
concrete_terms = ['formation', 'stage', 'age', 'ma', 'ammonite', 'stratigraph', 'isotope', 'ratio', 'section', 'basin', 'boundary', 'thickness', 'species', 'tolerance', 'threshold', 'dataset']
text = (spec['statement'] + ' ' + spec['criteria']).lower()
hits = [t for t in concrete_terms if (' ' + t) in (' ' + text)]
print('Concrete geological/quantitative terms in statement+criteria:', hits)

# Check 2: criteria are domain-independent boilerplate (same text would fit any field)
generic = ['in-silico', 'analytical screening', 'lab confirmation', 'expert review']
print('Generic boilerplate phrases present:', [g for g in generic if g in text])
swap = spec['criteria'].replace('Geology', 'X')
print('Criteria mention Jurassic/Portugal at all:', any(w in spec['criteria'].lower() for w in ['jurassic', 'portugal']))

# Check 3: tier/verifier mismatch. Tier3 requires lab confirmation but the field is
# stratigraphy/heritage inventory, and adapter is a human peer-review one with no executable check.
verifier_is_pending = 'pending' in spec['verifier_repo']
print('verifier_repo is pending placeholder:', verifier_is_pending)

# Check 4: OR-gate in criteria: 'lab confirmation OR expert review' => lab stage optional.
or_gate = ' or ' in spec['criteria'].lower()
print('Second stage is an OR-gate (lab or expert review):', or_gate)

# Gaming demo: any narrative payload passes a verifier defined only by 'expert review'.
def pending_verifier(payload):
    # no executable rules exist; acceptance is delegated to a human reviewer
    return {'machine_checked': False, 'accepts_any_payload': True}

trivial = [{'claim': 'The Jurassic of Portugal is important.'}, {'claim': ''}, {'claim': 'x' * 5}]
res = [pending_verifier(p) for p in trivial]
print('Machine-check outcomes for trivial/empty payloads:', json.dumps(res))

assert not hits
assert or_gate and verifier_is_pending
assert all(r['accepts_any_payload'] and not r['machine_checked'] for r in res)
print('PROOF: no concrete target, no quantitative acceptance rule, optional lab stage; any payload is indistinguishable under spec.')
