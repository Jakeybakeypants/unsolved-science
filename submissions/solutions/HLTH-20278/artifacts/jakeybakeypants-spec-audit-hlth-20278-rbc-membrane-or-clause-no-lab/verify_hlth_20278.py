import string

spec = {
    'id': 'HLTH-20278',
    'title': 'Historical View and Some Unsolved Problems in Red Blood Cell Membrane Research',
    'subfield': 'Gastroenterology & Hepatology',
    'statement': ('Peer-reviewed open frontier (2025, 11 citations) in Medicine & Clinical Sciences > '
                  'Gastroenterology & Hepatology. Ready for anti-loophole formalization, benchmarking, '
                  'or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20278',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
}

TRANS = str.maketrans({c: ' ' for c in string.punctuation})


def toks(s):
    return set(s.lower().translate(TRANS).split())


stop = {'and', 'in', 'of', 'some', 'the', 'a', 'view'}
title_content = toks(spec['title']) - stop
stmt_tokens = toks(spec['statement'])

# 1. Statement never states the problem named in the title
overlap = title_content & stmt_tokens
print('Title content words:', sorted(title_content))
print('Title words appearing in statement:', sorted(overlap), '-> count =', len(overlap))

# 2. Domain mismatch: title is RBC/hematology/membrane biology, subfield is GI/hepatology
heme_terms = {'red', 'blood', 'cell', 'membrane'}
gi_stems = ('gastr', 'hepat', 'liver', 'bile', 'intestin', 'colon', 'digest', 'gut', 'bowel', 'pancrea')
title_heme = sorted(heme_terms & toks(spec['title']))
title_gi = sorted(t for t in toks(spec['title']) if t.startswith(gi_stems))
print('Hematology/membrane terms in title:', title_heme, '| GI/hepatology terms in title:', title_gi)
print('Subfield/title token overlap:', sorted(toks(spec['subfield']) & toks(spec['title'])))

# 3. Criteria contain no quantitative threshold, metric, dataset, or named observable
crit = spec['criteria']
has_digit = any(ch.isdigit() for ch in crit)
metric_words = {'auc', 'rmse', 'p', 'pvalue', 'threshold', 'fdr', 'effect', 'dataset', 'cohort', 'assay',
                'sensitivity', 'specificity', 'error', 'tolerance', 'seed', 'baseline'}
metric_hits = sorted(metric_words & toks(crit))
print('Digits in criteria:', has_digit, '| metric/threshold words in criteria:', metric_hits)

# 4. Literal reading of the criteria as an acceptance predicate.
# Stage 1 (in-silico screening) has no defined predicate, so nothing can fail it.
# Stage 2 is a disjunction: lab confirmation OR expert review.
def literal_verifier(payload, lab_confirmed, expert_ok):
    stage1 = True  # criteria define no checkable condition
    stage2 = lab_confirmed or expert_ok
    return stage1 and stage2

payloads = [
    {},
    {'claim': 'garbage', 'data': [0, 0, 0]},
    {'claim': 'RBC membranes are made of cheese', 'p_value': 0.99},
    {'claim': 'RBC membrane skeleton is irrelevant to hepatology', 'effect': -1e9},
]
accepted = 0
for p in payloads:
    ok = literal_verifier(p, lab_confirmed=False, expert_ok=True)
    accepted += ok
    print('payload', p, '-> accepted with NO wet-lab step:', ok)
print('accepted without lab: %d/%d' % (accepted, len(payloads)))

sets = ('lab' in crit.lower(), ' or ' in crit.lower())
print('Criteria mention lab:', sets[0], '| contains OR-disjunction bypassing lab:', sets[1])
print('verifier_repo is placeholder:', 'pending' in spec['verifier_repo'])

assert len(overlap) == 0
assert title_heme and not title_gi
assert not has_digit and not metric_hits
assert accepted == len(payloads)
assert sets[1] and 'pending' in spec['verifier_repo']
print('PROOF: tier3_hybrid_lab is nominal. Stage 1 is vacuous, the lab stage is optional via OR, '
      'the statement states no problem, and the subfield mismatches the title.')
