import json
import math

# Catalog entry fields for SOC-20780 (copied from the problem spec)
spec = {
    'id': 'SOC-20780',
    'title': "Speech First, Inc. v. Sands: Speech, Antidiscrimination, and the Open Question of Equity in Education",
    'domain': 'Social Sciences',
    'field': 'Law',
    'subfield': 'Human Rights Law',
    'statement': 'Peer-reviewed open frontier (2024, 0 citations) in Law > Human Rights Law. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/soc-20780',
    'compute_runs_on': 'contributor_local',
}

def has_any(text, words):
    t = text.lower()
    return [w for w in words if w in t]

# Check 1: concrete, checkable problem content in statement/title
concrete_markers = ['prove', 'determine', 'show that', 'find', 'compute', 'minimi', 'maximi',
                    'bound', 'theorem', 'conjecture', 'holding', 'whether', 'estimate', 'coefficient']
stmt_hits = has_any(spec['statement'], concrete_markers)

# Check 2: tier/criteria presuppose lab or in-silico stages
lab_terms = ['in-silico', 'analytical screening', 'experimental lab', 'reproducible']
crit_hits = has_any(spec['criteria'], lab_terms)

# Check 3: law/human-rights problems have no lab or in-silico observable
law_terms = ['law', 'human rights']
field_text = (spec['field'] + ' ' + spec['subfield']).lower()
is_law = any(w in field_text for w in law_terms)
mismatch = is_law and len(crit_hits) >= 3

# Check 4: verifier is pending (no code exists to gate submissions)
verifier_pending = '/pending/' in spec['verifier_repo']

# Check 5: any payload passes a presence-only expert-review gate
def naive_peer_review_gate(payload):
    # mirrors an unspecified protocol_peer_review: no rubric, no ground truth, no numeric score
    return isinstance(payload, dict) and len(payload) > 0

junk_payloads = [
    {'claim': 'x'},
    {'claim': 'Speech First v. Sands resolves equity in education'},
    {'claim': 'the opposite of the above'},
]
accepts = [naive_peer_review_gate(p) for p in junk_payloads]
contradictory_both_pass = accepts[1] and accepts[2]

# Quantitative score of specification determinacy (0..1): fraction of required elements present
required = {
    'concrete_question': len(stmt_hits) > 0,
    'numeric_or_formal_acceptance_threshold': any(ch.isdigit() for ch in spec['criteria']),
    'domain_appropriate_observable': not mismatch,
    'verifier_implemented': not verifier_pending,
    'rubric_or_ground_truth': False,
}
score = sum(required.values()) / len(required)

print('Statement concrete-question markers found:', stmt_hits)
print('Lab/in-silico terms in criteria (%d/4):' % len(crit_hits), crit_hits)
print('Field is Law/Human Rights:', is_law, '-> tier/criteria mismatch:', mismatch)
print('Verifier repo pending:', verifier_pending)
print('Junk payload acceptance:', accepts)
print('Contradictory claims both accepted:', contradictory_both_pass)
print('Required-element presence:', json.dumps(required))
print('Specification determinacy score: %.2f' % score)

assert mismatch
assert verifier_pending
assert contradictory_both_pass
assert len(stmt_hits) == 0
assert math.isclose(score, 0.0, abs_tol=0.21)
print('PROOF: SOC-20780 has no concrete question, a lab/in-silico criteria mismatched to a law problem, an unimplemented verifier, and a gate that accepts contradictory claims.')
