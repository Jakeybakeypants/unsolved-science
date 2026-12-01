import json
import math

spec = {
    'id': 'SOC-20629',
    'title': 'Developing and implementing a smart specialisation strategy at regional level: some open questions',
    'domain': 'Social Sciences',
    'subfield': 'Public Administration & Policy',
    'statement': 'Peer-reviewed open frontier (2013, 11 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20629',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}

v = spec['verification']
checks = {}

# 1. Tier requires a wet lab / experimental stage; a regional policy question has none.
checks['tier_mentions_lab'] = 'lab' in v['tier']
policy_words = ['policy', 'public administration', 'regional', 'strategy', 'specialisation']
text = (spec['title'] + ' ' + spec['subfield']).lower()
checks['problem_is_policy'] = any(w in text for w in policy_words)
checks['mismatch_lab_vs_policy'] = checks['tier_mentions_lab'] and checks['problem_is_policy']

# 2. Statement contains no concrete, checkable target: no equation, quantity, threshold, region, dataset.
concrete_markers = ['=', '<', '>=', 'at least', 'threshold', 'dataset', 'region ', 'index', 'rate', 'error']
stmt = spec['statement'].lower()
hits = [m for m in concrete_markers if m in stmt]
checks['concrete_markers_found'] = hits
checks['no_concrete_target'] = len(hits) == 0

# 3. Verifier is pending and the adapter is human review: no machine-checkable acceptance.
checks['verifier_pending'] = 'pending' in v['verifier_repo']
checks['human_only_adapter'] = 'peer_review' in v['adapter']

# 4. Criteria is the generic template: contains no problem-specific token.
crit = v['criteria'].lower()
specific = [w for w in ['smart specialisation', 'regional', 'eu', 'cohesion', 'ris3', 'policy'] if w in crit]
checks['problem_specific_tokens_in_criteria'] = specific
checks['criteria_generic'] = len(specific) == 0

# 5. Any payload passes: an acceptance score is independent of the submission content.
def acceptance(payload):
    # No machine verifier exists; acceptance depends only on spec fields, never payload.
    return v['adapter'] == 'protocol_peer_review'

payloads = [{}, {'x': 1}, {'text': 'lorem ipsum'}, {'claim': 'smart specialisation solved'}]
results = [acceptance(p) for p in payloads]
checks['acceptance_independent_of_payload'] = len(set(results)) == 1

print(json.dumps(checks, indent=2))
assert checks['mismatch_lab_vs_policy']
assert checks['no_concrete_target']
assert checks['criteria_generic']
assert checks['acceptance_independent_of_payload']
print('PROOF: SOC-20629 is a policy problem tagged tier3_hybrid_lab (experimental lab stage), '
      'has no concrete target, generic criteria, and payload-independent acceptance.')
