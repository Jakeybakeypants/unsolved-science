import math

spec = {
    'id': 'SOC-20538',
    'title': 'How is a Doer done. The anniversary interview with N.N. Nechaev. Part 2. Some Unsolved Problems of Psychology and the Possibilities of their Solution',
    'subfield': 'Developmental Psychology',
    'statement': 'Peer-reviewed open frontier (2022, 0 citations) in Psychology > Developmental Psychology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20538',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

print('=== Static checks on SOC-20538 spec ===')

# 1. No quantitative content at all in the acceptance criteria / statement
digits_in_criteria = sum(ch.isdigit() for ch in spec['criteria'])
print('digits in criteria:', digits_in_criteria)
assert digits_in_criteria == 0
for w in ('threshold', 'effect size', 'sample', 'p-value', 'alpha', 'power', 'metric', 'hypothesis'):
    assert w not in (spec['criteria'] + spec['statement']).lower()
print('no threshold / metric / sample size / hypothesis / alpha / power anywhere')

# 2. Source is an interview, not a formulated problem
assert 'interview' in spec['title'].lower()
print('title identifies source as an interview; statement is generic template text')

# 3. Verifier is a pending placeholder
assert 'pending' in spec['verifier_repo']
print('verifier_repo is under verifiers/pending -> no executable verifier')

# 4. Tier vs runtime mismatch
assert spec['tier'] == 'tier3_hybrid_lab' and spec['compute_runs_on'] == 'contributor_local'
print('tier3_hybrid_lab claims a lab stage but compute runs on contributor_local')

# 5. Logical ambiguity: 'lab confirmation OR expert review'
crit = spec['criteria']
head, tail = crit.split('followed by ')
alts = [a.strip(' .') for a in tail.split(' or ')]
print('stage-2 alternatives:', alts)
assert len(alts) == 2

# Literal verifier implementations of the criteria
def stage1(sub):
    # 'reproducible screening' defines no quantity, no pass condition,
    # so the only checkable thing is that the submission is non-empty text.
    return isinstance(sub.get('text'), str) and len(sub['text']) > 0

def strict_reading(sub, lab_ok, expert_approvals, n_experts, k_required):
    return stage1(sub) and lab_ok and expert_approvals >= k_required

def lenient_reading(sub, lab_ok, expert_approvals, n_experts, k_required):
    return stage1(sub) and (lab_ok or expert_approvals >= k_required)

null_submission = {'text': 'The interview was read. No problem, hypothesis or data.'}
res_strict = strict_reading(null_submission, False, 1, 1, 1)
res_lenient = lenient_reading(null_submission, False, 1, 1, 1)
print('\n=== Null (content-free) submission, no lab work, one approving reviewer ===')
print('strict (lab AND review) accepts :', res_strict)
print('lenient (lab OR review) accepts :', res_lenient)
assert res_strict is False and res_lenient is True
print('Same submission passes/fails depending on reading -> ambiguous spec')

# 6. Reviewer count / threshold unspecified -> sybil panel attack
print('\n=== Unspecified panel size/threshold: chance a content-free submission is approved ===')
p = 0.05  # per-reviewer chance of approving an empty submission (conservative)
for n in (1, 10, 30, 60):
    any_one = 1 - (1 - p) ** n  # 'any expert approves' threshold
    print(f'n_reviewers={n:3d}  P(approve | threshold=1) = {any_one:.3f}')
assert 1 - (1 - p) ** 60 > 0.95

# majority threshold for contrast
def binom_tail(n, k, p):
    return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))
print('P(approve | majority of 60) =', f'{binom_tail(60, 31, p):.2e}')

print('\nCONCLUSION: SOC-20538 has no formal target, no numeric acceptance rule,')
print('an optional lab stage via "or", an unspecified reviewer panel/threshold,')
print('and no executable verifier; a content-free submission can be accepted.')
