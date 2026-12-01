import itertools
import json

SPEC = {
    'id': 'SOC-20462',
    'title': 'Responsible entrepreneurship, social innovation, and value creation for grand challenges',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Entrepreneurship & Innovation',
    'statement': 'Peer-reviewed open frontier (2026, 4 citations) in Business & Management \u203a Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20462',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}


def words(s):
    out = []
    for w in s.lower().replace('&', ' ').replace(',', ' ').replace('.', ' ').replace('(', ' ').replace(')', ' ').split():
        out.append(w.strip())
    return out


print('=== Check 1: statement carries no problem-specific content ===')
stop = {'and', 'for'}
title_words = [w for w in words(SPEC['title']) if w not in stop]
sub_words = set(words(SPEC['subfield']))
stmt_words = set(words(SPEC['statement']))
residual = [w for w in title_words if w not in sub_words]
hit = [w for w in residual if w in stmt_words]
print('title content words:', title_words)
print('after removing taxonomy-label words:', residual)
print('residual title words appearing in statement: %d / %d' % (len(hit), len(residual)))
assert len(hit) == 0

print()
print('=== Check 2: criteria contain no measurable acceptance quantity ===')
crit = SPEC['criteria'].lower()
numeric_chars = sum(c.isdigit() for c in crit)
required_terms = ['threshold', 'reviewer', 'quorum', 'metric', 'baseline', 'effect size',
                  'sample', 'p-value', 'rubric', 'score', 'dataset', 'pass']
missing = [t for t in required_terms if t not in crit]
print('digits in criteria:', numeric_chars)
print('terms absent from criteria: %d / %d' % (len(missing), len(required_terms)), missing)
assert numeric_chars == 0 and len(missing) == len(required_terms)

print()
print('=== Check 3: tier/adapter/domain mismatch and missing verifier ===')
print('tier:', SPEC['tier'], '| adapter:', SPEC['adapter'], '| domain:', SPEC['domain'])
print('criteria require lab confirmation:', 'lab confirmation' in crit)
print('verifier_repo is pending placeholder:', 'pending' in SPEC['verifier_repo'])
print('compute_runs_on contributor_local (no trusted execution):', SPEC['compute_runs_on'] == 'contributor_local')
assert 'lab confirmation' in crit and 'pending' in SPEC['verifier_repo']
print('Stage 1 asks for in-silico screening of an undefined object; stage 2 asks for a wet-lab test in a')
print('management-studies topic; the OR-branch (expert review) makes stage 2 vacuous.')

print()
print('=== Check 4: acceptance rule is undefined, so verdicts are arbitrary ===')
N = 5
rules = {
    'any_one': lambda v: sum(v) >= 1,
    'majority': lambda v: sum(v) > len(v) / 2,
    'two_thirds': lambda v: sum(v) >= 2 * len(v) / 3,
    'unanimous': lambda v: sum(v) == len(v),
}
disagree = 0
total = 0
for v in itertools.product([0, 1], repeat=N):
    total += 1
    verdicts = {k: f(v) for k, f in rules.items()}
    if len(set(verdicts.values())) > 1:
        disagree += 1
print('5-reviewer vote vectors where equally plausible rules disagree: %d / %d (%.1f%%)' % (disagree, total, 100.0 * disagree / total))
assert disagree > 0.8 * total
example = (1, 1, 0, 0, 0)
print('example votes', example, {k: bool(f(example)) for k, f in rules.items()})

print()
print('=== Check 5: Sybil / self-selected reviewers flip any verdict ===')
honest = [0, 0, 0]
for name, f in rules.items():
    k_needed = None
    for k in range(0, 200):
        if f(honest + [1] * k):
            k_needed = k
            break
    print('%-10s: 3 honest rejections overturned by %s attacker-controlled approvals' % (name, k_needed))
k_major = next(k for k in range(200) if rules['majority'](honest + [1] * k))
assert k_major == 4
print('Reviewer pool, identity, independence and conflict-of-interest rules are unspecified and')
print('execution is contributor_local, so the submitter can supply the reviews.')

print()
print('RESULT: SOC-20462 has no falsifiable target, no acceptance rule, and a tier that cannot be executed.')
print(json.dumps({'problem': SPEC['id'], 'loophole': True}))
