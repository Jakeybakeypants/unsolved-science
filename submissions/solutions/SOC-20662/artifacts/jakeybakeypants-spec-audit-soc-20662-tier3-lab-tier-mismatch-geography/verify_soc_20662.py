import json

spec = {
    'id': 'SOC-20662',
    'title': 'Open Questions on Writing and the Use of Croatian Exonyms on MapS',
    'domain': 'Social Sciences',
    'field': 'Geography',
    'subfield': 'Physical Geography',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (2019, 5 citations) in Geography > Physical Geography. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verifier_repo': 'verifiers/pending/soc-20662',
}

text = (spec['title'] + ' ' + spec['statement']).lower()

# Check 1: topic is toponymy / cartography / linguistics, not physical geography
linguistic_terms = ['exonym', 'writing', 'croatian', 'maps']
physical_terms = ['terrain', 'climate', 'geomorph', 'hydrolog', 'soil', 'glaci', 'erosion']
ling_hits = [t for t in linguistic_terms if t in text]
phys_hits = [t for t in physical_terms if t in text]

# Check 2: tier demands a lab stage
lab_required = 'experimental lab' in spec['criteria'].lower()

# Check 3: a concrete quantitative/testable target
concrete_markers = ['prove', 'bound', 'estimate', 'compute', 'show that', 'dataset', 'threshold', 'metric']
concrete_hits = [m for m in concrete_markers if m in text or m in spec['criteria'].lower()]

# Check 4: verifier is pending
pending = 'pending' in spec['verifier_repo']

# Check 5: peer review adapter accepts any string, so a trivial payload passes
def protocol_peer_review_stub(payload):
    # no machine-checkable constraint is defined in the spec: any non-empty text satisfies 'expert review'
    return bool(payload)

trivial_pass = protocol_peer_review_stub('Croatian exonyms are written in many ways.')
garbage_pass = protocol_peer_review_stub('lorem ipsum')

print('linguistic/toponymy hits in title+statement:', ling_hits)
print('physical-geography hits in title+statement:', phys_hits)
print('criteria require experimental lab stage:', lab_required)
print('concrete quantitative markers found:', concrete_hits)
print('verifier_repo is pending placeholder:', pending)
print('trivial payload accepted by peer-review adapter:', trivial_pass)
print('garbage payload accepted by peer-review adapter:', garbage_pass)

assert len(ling_hits) >= 3 and not phys_hits
assert lab_required and not concrete_hits and pending
assert trivial_pass and garbage_pass
print('PROOF: subfield mismatch + inapplicable lab stage + no concrete target + no executable verifier')
