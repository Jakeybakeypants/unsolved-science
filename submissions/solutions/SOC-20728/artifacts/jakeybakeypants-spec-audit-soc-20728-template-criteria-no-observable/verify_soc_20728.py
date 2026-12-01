import random

SPEC = {
    'id': 'SOC-20728',
    'title': 'Ambiguities, Dualities and Metaphors in Intellectual Capital Research and Practice: Some Open Questions',
    'domain': 'Social Sciences',
    'statement': 'Peer-reviewed open frontier (2012, 1 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20728',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'source_doi': '10.2139/ssrn.2152684',
}

text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()

# 1. Problem-specific content check
problem_tokens = ['intellectual capital', 'ambigu', 'dualit', 'metaphor']
hits = {t: text.count(t) for t in problem_tokens}
print('Problem-specific tokens in statement+criteria:', hits)
assert sum(hits.values()) == 0

# 2. Quantitative acceptance content check
digits_in_criteria = sum(c.isdigit() for c in SPEC['criteria'])
threshold_words = ['threshold', 'p-value', 'error', 'tolerance', 'metric', 'score', 'sample', 'effect size']
thr = sum(w in text for w in threshold_words)
print('Digits in criteria:', digits_in_criteria, '| threshold/metric words:', thr)
assert digits_in_criteria == 0 and thr == 0

# 3. Tier / verifier mismatch
print('verifier_repo is pending placeholder:', 'pending' in SPEC['verifier_repo'])
print('domain =', SPEC['domain'], '| source is SSRN conceptual essay (DOI prefix 10.2139/ssrn):',
      SPEC['source_doi'].startswith('10.2139/ssrn'))
# The criteria says 'lab confirmation OR expert review'. The lab stage is optional,
# so the hybrid_lab tier collapses to unstructured expert opinion.
lab_optional = 'lab confirmation or expert review' in SPEC['criteria']
print('Lab stage optional (OR expert review):', lab_optional)
assert lab_optional

# 4. Mock verifier: the most that can be mechanically derived from the criteria
# text is a check for the two stage keywords. Test whether the verdict depends on content.
def mock_verify(payload: str) -> bool:
    p = payload.lower()
    stage1 = ('in-silico' in p) or ('analytical' in p)
    stage2 = ('lab confirmation' in p) or ('expert review' in p)
    return stage1 and stage2

rng = random.Random(0)
filler = ['synergy', 'banana', 'orbit', 'lorem', 'ipsum', 'quark', 'tulip', 'zebra', 'cobalt', 'fjord']
accepted = 0
N = 500
for _ in range(N):
    words = [rng.choice(filler) for _ in range(30)]
    words.insert(rng.randrange(30), 'in-silico')
    words.insert(rng.randrange(30), 'expert review')
    accepted += mock_verify(' '.join(words))
print(f'Random nonsense payloads accepted: {accepted}/{N}')
assert accepted == N

claim_a = 'in-silico analytical screening shows intellectual-capital metaphors are fully resolved; expert review agrees'
claim_b = 'analytical screening shows intellectual-capital dualities are irreducibly unresolvable; expert review agrees'
print('Contradictory claim A accepted:', mock_verify(claim_a))
print('Contradictory claim B accepted:', mock_verify(claim_b))
assert mock_verify(claim_a) and mock_verify(claim_b)

# A payload on a different subject entirely also passes
off_topic = 'analytical note on protein folding with expert review'
print('Off-topic payload accepted:', mock_verify(off_topic))
assert mock_verify(off_topic)

print('RESULT: no checkable observable, accept/reject is independent of problem content; tier3 lab stage is vacuous.')
