import math

spec = {
    'id': 'SOC-20277',
    'title': 'Crafting Mission-Oriented Innovation Ecosystems: Strategic Levers for Directing Collaborative Innovation Toward the Grand Challenges',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'statement': 'Peer-reviewed open frontier (2022, 31 citations) in Business & Management > Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20277',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

print('=== Check 1: acceptance-rule fields present in criteria? ===')
needed = ['threshold', 'quorum', 'reviewers', 'panel', 'metric', 'rubric', 'score', 'minimum', 'majority', 'unanimous', 'conflict', 'independent', 'seed', 'dataset', 'hypothesis', 'effect']
text = spec['criteria'].lower()
missing = [w for w in needed if w not in text]
digits = [c for c in text if c.isdigit()]
print('missing acceptance terms: %d of %d' % (len(missing), len(needed)))
print('numeric tokens in criteria:', len(digits))
assert len(missing) == len(needed) and len(digits) == 0

print('\n=== Check 2: stage-2 disjunction collapses the lab tier ===')
stage2 = text.split('followed by')[1]
branches = [b.strip(' .') for b in stage2.split(' or ')]
print('stage-2 branches:', branches)
lab_required = len(branches) == 1
print('lab confirmation mandatory under tier3_hybrid_lab?', lab_required)
assert not lab_required
print('domain =', spec['domain'], '-> no wet-lab assay exists for a management-theory question; the lab branch is vacuous,')
print('so tier3_hybrid_lab is effectively just unspecified expert opinion.')

print('\n=== Check 3: statement/criteria carry no problem-specific content ===')
stop = set('for the of and to a in toward directing crafting'.split())
title_words = set(w.strip(',:').lower() for w in spec['title'].split()) - stop
content = (spec['statement'] + ' ' + spec['criteria']).lower()
overlap = sorted(w for w in title_words if w in content)
print('title keywords appearing in statement+criteria:', overlap)
generic = spec['statement'].replace('Business & Management > Entrepreneurship & Innovation', '<FIELD>')
print('statement after masking the field name is a generic template:', generic)
assert 'mission-oriented' not in content and 'ecosystems' not in content
print('verifier_repo is a pending placeholder:', spec['verifier_repo'])
assert 'pending' in spec['verifier_repo']

print('\n=== Check 4: same reviewer votes, different verdicts (exact binomial) ===')
def p_pass(n, k, p):
    return sum(math.comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k, n + 1))

p_accept = 0.30
print('A weak, non-formalised claim; each independent reviewer accepts it with p = %.2f' % p_accept)
rows = []
for n in (1, 3, 5, 9, 20):
    any_one = p_pass(n, 1, p_accept)
    maj = p_pass(n, n // 2 + 1, p_accept)
    una = p_pass(n, n, p_accept)
    rows.append((n, any_one, maj, una))
    print('panel n=%2d  any-one=%.4f  majority=%.4f  unanimous=%.6f' % (n, any_one, maj, una))
lo = min(min(r[1:]) for r in rows)
hi = max(max(r[1:]) for r in rows)
print('pass probability for the identical claim ranges from %.6f to %.4f' % (lo, hi))
assert hi > 0.99 and lo < 0.01

print('\nSelf-selected panel (compute_runs_on = contributor_local, reviewer pool unspecified):')
friendly = p_pass(3, 2, 0.95)
print('contributor-chosen 3 friendly experts (p=0.95 each), majority rule -> pass prob %.4f' % friendly)
assert friendly > 0.99

print('\nCONCLUSION: the spec defines no concrete problem, no panel size, quorum, independence rule or rubric.')
print('The same weak claim passes with probability from <1%% to >99%% depending on unstated choices,')
print('and the mandatory-looking lab stage is optional via the "or expert review" branch.')
