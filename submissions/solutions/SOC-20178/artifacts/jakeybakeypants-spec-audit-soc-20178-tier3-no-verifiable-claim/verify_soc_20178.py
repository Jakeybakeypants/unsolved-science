import json

spec = {
    'id': 'SOC-20178',
    'title': 'The future of grand challenges research: Retiring a hopeful concept and endorsing research principles',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'statement': 'Peer-reviewed open frontier (2022, 131 citations) in Business & Management > Strategic Management. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/soc-20178',
}

# Check 1: does the statement contain a concrete, checkable target?
quant_markers = ['prove', 'bound', 'estimate', 'threshold', 'p <', 'p<', 'effect size',
                 'sample', 'dataset', 'metric', 'accuracy', 'compute', 'minimi', 'maximi',
                 'theorem', 'conjecture', 'equals', 'at least', 'at most', 'hypothesis']
text = (spec['statement'] + ' ' + spec['criteria']).lower()
hits = [m for m in quant_markers if m in text]
print('Concrete-target markers found in statement+criteria:', hits)

# Check 2: tier/domain mismatch. Tier3 requires in-silico screening AND lab confirmation.
tier_requires_lab = 'lab' in spec['tier']
domain_has_lab = spec['domain'] not in ('Social Sciences',) and spec['field'] != 'Business & Management'
print('Tier requires wet/experimental lab stage:', tier_requires_lab)
print('Domain/field plausibly has a lab/in-silico stage:', domain_has_lab)

# Check 3: unconditional-accept gaming. Any 'screening' claim is vacuous because no
# observable, dataset, or acceptance threshold is defined; the verifier is pending.
def verifier(submission):
    # The only well-defined acceptance rule derivable from the spec:
    # stage1 needs a defined observable/threshold (none exists) -> any text passes or none passes.
    observables = []  # none specified anywhere
    return {'stage1_checkable': len(observables) > 0, 'stage2': 'expert review (unspecified reviewers/rubric)'}

subs = [
    {'claim': 'Grand challenges concept should be retired'},
    {'claim': 'Grand challenges concept should be retained and expanded'},
    {'claim': 'Opposite conclusion, different rubric'},
]
res = [verifier(s) for s in subs]
for s, r in zip(subs, res):
    print(s['claim'], '->', r)

# Contradictory claims receive identical verifier outputs: the spec cannot discriminate.
identical = all(r == res[0] for r in res)
print('Contradictory submissions indistinguishable by spec:', identical)
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])

assert not hits
assert tier_requires_lab and not domain_has_lab
assert identical
print('PROOF: no checkable claim, tier3 lab stage inapplicable to a conceptual management essay,')
print('and contradictory positions are indistinguishable under the stated criteria.')
