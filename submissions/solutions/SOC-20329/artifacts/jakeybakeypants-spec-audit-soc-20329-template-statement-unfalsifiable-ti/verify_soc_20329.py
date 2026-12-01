import itertools

SPEC = {
    'id': 'SOC-20329',
    'title': 'Planetary Grand Challenges: A Call for Interdisciplinary Partnerships',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'publication_year': 2019,
    'cited_by_count': 17,
    'statement': 'Peer-reviewed open frontier (2019, 17 citations) in Business & Management \u203a Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20329',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}

def words(s):
    out = []
    for w in s.lower().replace(',', ' ').replace('.', ' ').replace('(', ' ').replace(')', ' ').split():
        out.append(w.strip())
    return set(out)

print('=== Check 1: statement carries zero information about the title ===')
content = {'planetary', 'grand', 'challenges', 'challenge', 'interdisciplinary', 'partnerships', 'partnership', 'call'}
body = words(SPEC['statement']) | words(SPEC['verification']['criteria'])
overlap = content & body
print('title content words:', sorted(content))
print('overlap with statement+criteria:', sorted(overlap), '-> count =', len(overlap))
assert len(overlap) == 0

def gen_statement(year, cites, field, sub):
    return ('Peer-reviewed open frontier (%d, %d citations) in %s \u203a %s. '
            'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.') % (year, cites, field, sub)

regen = gen_statement(SPEC['publication_year'], SPEC['cited_by_count'], SPEC['field'], SPEC['subfield'])
print('statement is a pure function of (year, citations, field, subfield):', regen == SPEC['statement'])
assert regen == SPEC['statement']
# any two unrelated papers in the same subfield/year/citation bucket get an identical statement
print('Two different papers, same bucket, identical statement:',
      gen_statement(2019, 17, 'Business & Management', 'Organizational Behavior & Human Resources') == SPEC['statement'])

print()
print('=== Check 2: criteria contain no measurable acceptance predicate ===')
crit = SPEC['verification']['criteria']
has_digit = any(c.isdigit() for c in crit)
metric_terms = ['threshold', 'error', 'p-value', 'effect size', 'dataset', 'baseline', 'score', 'accuracy', 'sample', 'n =']
found = [t for t in metric_terms if t in crit.lower()]
print('digits in criteria:', has_digit, '| metric terms found:', found)
assert not has_digit and not found
print('verifier_repo is pending placeholder:', 'pending' in SPEC['verification']['verifier_repo'])

print()
print('=== Check 3: logical structure collapses the lab tier to self-asserted review ===')
# Criteria: Stage1(in-silico/analytical screening, undefined) AND (lab_confirmation OR expert_review)
# Stage 1 has no defined input, metric or pass level, so any asserted screening is accepted.
def verdict(stage1_asserted, lab, expert):
    return stage1_asserted and (lab or expert)

rows = []
for s1, lab, exp in itertools.product([False, True], repeat=3):
    rows.append((s1, lab, exp, verdict(s1, lab, exp)))
passing = [r for r in rows if r[3]]
no_lab_pass = [r for r in passing if not r[1]]
print('passing combinations:', len(passing), 'of', len(rows))
print('passing combinations with NO lab experiment at all:', len(no_lab_pass), '(%.0f%%)' % (100.0 * len(no_lab_pass) / len(passing)))
# For an organizational-behavior / management 'call for partnerships' paper there is no wet-lab assay;
# lab=False always, so the only live branch is expert_review == a self-asserted flag.
live = [r for r in rows if not r[1]]
print('with lab impossible, verdict == expert flag for all rows:', all(r[3] == (r[0] and r[2]) for r in live))

print()
print('=== Check 4: verdict is independent of scientific content (contradictory claims both pass) ===')
claims = [
    'Interdisciplinary partnerships measurably improve planetary-challenge outcomes.',
    'Interdisciplinary partnerships measurably worsen planetary-challenge outcomes.',
    'Nothing can be concluded; the effect is zero.',
]
def spec_verdict(claim):
    # The only inputs the spec lets a verifier use are the flags above; claim text has no schema,
    # so it cannot influence the verdict.
    return verdict(True, False, True)
res = [spec_verdict(c) for c in claims]
for c, r in zip(claims, res):
    print(r, '<-', c)
assert all(res) and len(set(res)) == 1
print('Mutually contradictory claims receive the identical PASS verdict -> unfalsifiable.')

print()
print('=== Check 5: tier/adapter/compute mismatch ===')
v = SPEC['verification']
print('tier:', v['tier'], '| adapter:', v['adapter'], '| compute_runs_on:', v['compute_runs_on'])
print('Tier requires lab confirmation, but domain is', SPEC['domain'], '/', SPEC['field'],
      '; adapter is human peer review, with no executable verifier to run locally.')
print('RESULT: specification admits no objective, non-gameable acceptance test.')
