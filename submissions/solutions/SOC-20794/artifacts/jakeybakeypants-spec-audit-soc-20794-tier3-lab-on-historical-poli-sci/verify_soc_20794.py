import json

spec = {
    'id': 'SOC-20794',
    'title': 'Korean War: Open Questions',
    'domain': 'Social Sciences',
    'subfield': 'International Relations',
    'statement': 'Peer-reviewed open frontier (2020, 0 citations) in Political Science > International Relations. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/soc-20794',
}

# Check 1: statement contains a concrete, checkable claim?
concrete_markers = ['prove', 'show that', 'determine', 'compute', 'bound', 'whether', 'estimate', 'find', 'construct', 'minimum', 'maximum']
stmt = spec['statement'].lower()
hits = [m for m in concrete_markers if m in stmt]
print('Concrete-problem markers in statement:', hits)
print('Statement word count:', len(spec['statement'].split()))

# Check 2: title promises open questions (plural, unspecified)
title_is_generic = 'open questions' in spec['title'].lower()
print('Title is generic survey label:', title_is_generic)

# Check 3: criteria demand an in-silico stage and an experimental lab stage
crit = spec['criteria'].lower()
needs_lab = 'experimental lab' in crit
needs_insilico = 'in-silico' in crit
print('Criteria require in-silico stage:', needs_insilico)
print('Criteria require experimental lab stage:', needs_lab)

# Check 4: domain makes the lab stage inapplicable
historical_social_science = spec['domain'] == 'Social Sciences' and spec['subfield'] == 'International Relations'
print('Domain is historical/archival social science (no wet lab or simulator exists):', historical_social_science)

# Check 5: verifier is pending, adapter is free-form human review
print('Verifier is pending (no executable check):', 'pending' in spec['verifier_repo'])
print('Adapter is human peer review (non-deterministic):', spec['adapter'] == 'protocol_peer_review')

# Check 6: gaming demonstration. Any non-empty submission satisfies a vacuous
# criterion because no acceptance predicate is defined. Model the criterion
# as the only machine-checkable predicate available: nonempty text claims.
def vacuous_verifier(payload):
    # The spec defines no target quantity, so the only possible check is presence.
    return bool(payload.get('claim'))

submissions = [
    {'claim': 'The Korean War began because of X'},
    {'claim': 'The Korean War began because of NOT X'},
    {'claim': 'Unrelated assertion'},
]
accepted = [vacuous_verifier(s) for s in submissions]
print('Mutually contradictory/unrelated claims all accepted:', accepted)

assert not hits
assert title_is_generic and needs_lab and needs_insilico and historical_social_science
assert all(accepted)
print('RESULT: spec has no concrete target, requires an inapplicable lab stage, and admits contradictory claims under any checkable predicate.')
