import hashlib
import itertools

spec = {
    'id': 'SOC-20281',
    'title': 'From impact to impacting: A pragmatist perspective on tackling grand challenges',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': ('Peer-reviewed open frontier (2024, 28 citations) in Business & Management '
                  '\u203a Organizational Behavior & Human Resources. Ready for anti-loophole '
                  'formalization, benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20281',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
    'compute_runs_on': 'contributor_local',
}

def words(s):
    out, cur = [], ''
    for ch in s.lower():
        if ch.isalnum():
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return out

print('=== CHECK 1: statement carries no problem-specific content ===')
stop = {'from', 'to', 'a', 'on', 'of', 'the', 'and', 'in'}
title_w = {w for w in words(spec['title']) if w not in stop}
stmt_w = set(words(spec['statement']))
overlap = title_w & stmt_w
print('title content words :', sorted(title_w))
print('overlap with statement:', sorted(overlap))
assert len(overlap) == 0
print('=> statement shares 0 content words with the title; no question, quantity, or claim to verify.')

print('\n=== CHECK 2: criteria contain no measurable observable or threshold ===')
crit = spec['criteria'].lower()
metric_terms = ['threshold', 'metric', 'score', 'error', 'accuracy', 'tolerance', 'effect size',
                'p-value', 'sample', 'n =', 'rubric', 'quorum', 'reviewers', 'independent',
                'dataset', 'baseline', 'hypothesis']
hits = [t for t in metric_terms if t in crit]
has_digit = any(c.isdigit() for c in crit)
print('metric terms found:', hits, '| any digit:', has_digit)
assert not hits and not has_digit

print('\n=== CHECK 3: lab branch is vacuous for this domain, so the OR collapses to opinion ===')
rows = []
for s1, lab, expert in itertools.product([0, 1], repeat=3):
    rows.append((s1, lab, expert, int(s1 and (lab or expert))))
print('stage1 lab expert -> pass')
for r in rows:
    print('  ', r[0], '    ', r[1], ' ', r[2], '   ->', r[3])
# Business & Management / OB&HR perspective piece: no wet-lab assay exists, so lab=0 always.
feasible = [r for r in rows if r[1] == 0]
passing_without_lab = [r for r in feasible if r[3] == 1]
print('passing assignments with lab=0:', passing_without_lab)
assert passing_without_lab
print('=> tier3_hybrid_lab is effectively expert-review-only; the experimental stage is unsatisfiable and ignored.')

print('\n=== CHECK 4: stage-1 "reproducible screening" accepts content-free work ===')
def trivial_screen():
    # constant, content-free analysis: no data, no link to the source paper
    return 'screening complete: grand challenges are tackled'
h1 = hashlib.sha256(trivial_screen().encode()).hexdigest()
h2 = hashlib.sha256(trivial_screen().encode()).hexdigest()
print('run1', h1[:16], 'run2', h2[:16], 'identical:', h1 == h2)
assert h1 == h2
print('=> a constant script is perfectly reproducible, and the criteria define no output property beyond reproducibility.')

print('\n=== CHECK 5: reviewer rule unspecified -> verdict flips with interpretation ===')
votes = [1, 0, 0]  # one favourable reviewer (could be the submitter or an ally)
rules = {
    'any_one': lambda v: sum(v) >= 1,
    'majority': lambda v: sum(v) > len(v) / 2,
    'unanimous': lambda v: all(v),
}
res = {k: bool(f(votes)) for k, f in rules.items()}
print('same votes', votes, '->', res)
assert len(set(res.values())) == 2
self_review = [1]
print('submitter-as-sole-expert accepted under any_one:', rules['any_one'](self_review))
assert rules['any_one'](self_review)

print('\n=== CHECK 6: verifier is not executable / not independent ===')
print('verifier_repo:', spec['verifier_repo'], '| compute_runs_on:', spec['compute_runs_on'])
assert 'pending' in spec['verifier_repo']
print('=> no deterministic checker exists; results are contributor-local and self-reported.')

print('\nPROOF COMPLETE: SOC-20281 spec has no verifiable target, a vacuous lab stage, and an underdetermined review rule.')
