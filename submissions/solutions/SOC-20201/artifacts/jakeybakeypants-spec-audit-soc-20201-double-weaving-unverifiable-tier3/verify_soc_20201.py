import itertools

SPEC = {
    'id': 'SOC-20201',
    'title': 'Double Weaving: A Bottom-Up Process of Connecting Locations and Scales to Mitigate Grand Challenges',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': ('Peer-reviewed open frontier (2022, 83 citations) in Business & Management > '
                  'Organizational Behavior & Human Resources. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20201',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
}

STOP = set('a an the of to and or in for by with on at from is are be as this that'.split())


def toks(s):
    out = []
    for w in s.lower().replace('/', ' ').replace('>', ' ').replace('&', ' ').split():
        w = w.strip('.,:;()[]\'"')
        if w and w not in STOP:
            out.append(w)
    return out


# ---- Check A: the statement never states the problem ----
title_t = set()
for w in toks(SPEC['title']):
    title_t.update(w.split('-'))
state_t = set()
for w in toks(SPEC['statement']):
    state_t.update(w.split('-'))
overlap = title_t & state_t
print('A. title content tokens:', len(title_t), '| overlap with statement:', sorted(overlap))
assert len(overlap) == 0

# ---- Check B: criteria contain no decision rule ----
decision_vocab = ['threshold', 'tolerance', 'metric', 'error', 'p-value', 'seed', 'score',
                  'accuracy', 'effect', 'sample', 'n=', 'baseline', 'rubric', 'inter-rater',
                  'kappa', 'pass', 'fail', 'minimum', 'at least', 'dataset', 'schema']
crit = SPEC['criteria'].lower()
hits = [w for w in decision_vocab if w in crit]
digits = sum(c.isdigit() for c in crit)
print('B. decision-rule terms found in criteria:', hits, '| numeric chars:', digits)
assert not hits and digits == 0

# ---- Check C: tier/verifier mismatch and vacuous lab stage ----
# Literal criteria: accept = stage1 AND (lab OR expert_review).
# Nothing says which expert, what rubric, or what stage 1 outputs.
def literal_accept(stage1_attested, lab_done, expert_review_attested):
    return stage1_attested and (lab_done or expert_review_attested)


rows = []
for lab in (False, True):
    rows.append((lab, literal_accept(True, lab, True)))
print('C. lab_done -> accepted (expert review attested):', rows)
assert rows[0][1] is True  # accepted with NO lab at all
print('   domain =', SPEC['domain'], '/', SPEC['field'], '-> no wet/dry lab exists for this construct;',
      'tier is', SPEC['tier'], 'yet the lab stage is optional.')

# ---- Check D: contradictory submissions are indistinguishable ----
submissions = [
    {'claim': 'Double weaving improves grand-challenge mitigation', 'effect_sign': +1},
    {'claim': 'Double weaving worsens grand-challenge mitigation', 'effect_sign': -1},
    {'claim': 'Double weaving has no effect', 'effect_sign': 0},
    {'claim': '', 'effect_sign': 0},
]


def adapter_protocol_peer_review(sub):
    # The only inputs the literal criteria can use are attestations; claim content is unused.
    return literal_accept(True, False, True)


res = [adapter_protocol_peer_review(s) for s in submissions]
print('D. verdicts for contradictory/empty claims:', res)
assert all(res)

print('E. verifier_repo is a placeholder:', 'pending' in SPEC['verifier_repo'])
assert 'pending' in SPEC['verifier_repo']

# Count how many distinct predicates the criteria admit (any subset of 3 flags can be chosen as 'the' rule)
flags = 3
rules = 2 ** (2 ** flags)
print('F. boolean rules over 3 attestation flags consistent with prose (upper bound):', rules)
print('PROOF COMPLETE: SOC-20201 admits accept-anything outcomes, has no problem statement, and its lab tier is vacuous.')
