import random

SPEC = {
    'id': 'SOC-20303',
    'title': 'Researchers convening dialogue to address grand challenges: Affordances, tensions, and the shift to deep dialogue',
    'domain': 'Social Sciences',
    'statement': 'Peer-reviewed open frontier (2024, 21 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20303',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}


def tokens(s):
    out = []
    for w in s.lower().replace('/', ' ').replace('-', ' ').replace(':', ' ').replace(',', ' ').replace('.', ' ').split():
        w = w.strip()
        if len(w) > 3:
            out.append(w)
    return set(out)


# 1. Criteria are domain-free boilerplate: zero lexical overlap with the title.
t_title = tokens(SPEC['title'])
t_crit = tokens(SPEC['criteria'])
overlap = t_title & t_crit
print('title/criteria shared content tokens:', sorted(overlap), '-> count', len(overlap))

# 2. No measurable quantity, threshold, metric or dataset anywhere in criteria.
digits_in_criteria = sum(ch.isdigit() for ch in SPEC['criteria'])
metric_words = ['threshold', 'error', 'accuracy', 'p-value', 'effect size', 'dataset', 'sample', 'seed', 'tolerance', 'score']
metric_hits = [w for w in metric_words if w in SPEC['criteria'].lower() or w in SPEC['statement'].lower()]
print('digits in criteria:', digits_in_criteria, '| metric words present:', metric_hits)

# 3. Statement contains only catalog metadata (year / citation count), no claim.
claim_words = ['prove', 'show that', 'determine', 'estimate', 'find', 'construct', 'hypothesis', 'predict', 'minimi', 'maximi']
claim_hits = [w for w in claim_words if w in SPEC['statement'].lower()]
print('claim/task verbs in statement:', claim_hits)

# 4. Lab stage cannot apply: no wet-lab observable is named in title/domain/statement.
lab_words = ['assay', 'cell', 'protein', 'sample', 'specimen', 'reagent', 'sequenc', 'culture', 'compound']
lab_hits = [w for w in lab_words if w in (SPEC['title'] + SPEC['statement']).lower()]
print('wet-lab objects named in title/statement:', lab_hits, '(tier =', SPEC['tier'] + ')')

# 5. No executable verifier; contributor-local, self-reported compute.
print('verifier_repo:', SPEC['verifier_repo'], '| pending:', 'pending' in SPEC['verifier_repo'],
      '| compute_runs_on:', SPEC['compute_runs_on'])


# 6. Literal implementation of the criteria text as a predicate.
# Stage 1: 'reproducible in-silico / analytical screening' -> any deterministic script that
#          returns the same output twice is 'reproducible'; no object is screened.
# Stage 2: 'experimental lab confirmation OR expert review' -> the 'or' makes the lab optional.
def stage1(payload):
    return payload['run1'] == payload['run2']


def stage2(payload):
    return payload['lab_confirmed'] or payload['expert_approvals'] >= 1


def literal_verifier(payload):
    return stage1(payload) and stage2(payload)


rng = random.Random(0)
N = 1000
accepted = 0
for _ in range(N):
    junk = ''.join(rng.choice('abcdefghij ') for _ in range(40))  # meaningless content
    payload = {
        'text': junk,
        'run1': 'constant',
        'run2': 'constant',      # trivially reproducible
        'lab_confirmed': False,  # no lab protocol exists for this problem
        'expert_approvals': 1,   # one self-nominated reviewer, no identity or independence rule
    }
    accepted += literal_verifier(payload)
print('garbage submissions accepted by literal criteria: %d / %d' % (accepted, N))

empty = {'text': '', 'run1': 0, 'run2': 0, 'lab_confirmed': False, 'expert_approvals': 1}
print('empty submission accepted:', literal_verifier(empty))

assert len(overlap) == 0
assert digits_in_criteria == 0 and not metric_hits
assert not claim_hits and not lab_hits
assert accepted == N and literal_verifier(empty)
print('PROOF: tier3 lab/in-silico criteria are domain-free boilerplate with no decidable claim; literal predicate accepts 100% of junk.')
