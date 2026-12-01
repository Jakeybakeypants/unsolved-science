import math
import itertools

SPEC = {
    'id': 'SOC-20320',
    'title': 'Transformational Hybridity: Shape, Shake, and Shift Up for Societal Grand Challenges',
    'domain': 'Social Sciences',
    'statement': ('Peer-reviewed open frontier (2025, 18 citations) in Business & Management > '
                  'Organizational Behavior & Human Resources. Ready for anti-loophole '
                  'formalization, benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20320',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
    'compute_runs_on': 'contributor_local',
}

print('=== Check 1: the statement and criteria contain no problem-specific content ===')
stop = {'for', 'and', 'the', 'up'}
title_terms = [w.strip(':,.').lower() for w in SPEC['title'].split()]
title_terms = [w for w in title_terms if len(w) > 2 and w not in stop]
body = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
hits = [w for w in title_terms if w in body]
print('title content words :', title_terms)
print('appearing in statement+criteria:', hits)
assert len(hits) == 0

print('\n=== Check 2: the criteria define no measurable acceptance quantity ===')
c = SPEC['criteria']
has_digit = any(ch.isdigit() for ch in c)
quant_words = ['threshold', 'metric', 'score', 'error', 'p<', 'p <', 'n=', 'quorum',
               'minimum', 'at least', 'tolerance', '%', 'rubric', 'inter-rater']
found = [w for w in quant_words if w in c.lower()]
print('digits in criteria:', has_digit, '| quantitative terms found:', found)
assert (not has_digit) and not found

print('\n=== Check 3: tier/adapter/domain mismatch ===')
print('tier says hybrid lab; domain =', SPEC['domain'], '; adapter =', SPEC['adapter'])
print('verifier_repo =', SPEC['verifier_repo'], '(pending: no executable in-silico stage exists)')
stages = SPEC['criteria'].split('followed by')[1]
print('stage-2 text:', stages.strip())
print('stage 2 is a disjunction (lab OR expert review), so the lab requirement of tier3 is optional;')
print('the weaker branch (expert review) always suffices.')
assert ' or ' in stages and 'pending' in SPEC['verifier_repo']
print('stage 1 runs on', SPEC['compute_runs_on'], '-> self-reported, nothing the maintainers can re-run.')

print('\n=== Check 4: acceptance rule is non-identifiable (quorum/threshold unspecified) ===')
N = 5
rules = {
    'simple_majority(>=3/5)': lambda k: k >= 3,
    'supermajority(>=4/5)': lambda k: k >= 4,
    'unanimity(5/5)': lambda k: k == 5,
    'single_endorsement(>=1/5)': lambda k: k >= 1,
}
total = 0
disagree = 0
for votes in itertools.product([0, 1], repeat=N):
    k = sum(votes)
    outs = {name: f(k) for name, f in rules.items()}
    total += 1
    if len(set(outs.values())) > 1:
        disagree += 1
frac = disagree / total
print('vote patterns where equally-plausible rules disagree: %d/%d = %.3f' % (disagree, total, frac))
assert frac > 0.9

print('\n=== Check 5: reviewer-selection gaming (reviewer pool unspecified) ===')

def p_accept(p, n=5, thr=3):
    return sum(math.comb(n, k) * p**k * (1 - p)**(n - k) for k in range(thr, n + 1))

indep = p_accept(0.30)
friendly = p_accept(0.85)
print('P(accept) with independent reviewers (p=0.30, majority of 5): %.4f' % indep)
print('P(accept) with submitter-chosen friendly reviewers (p=0.85): %.4f' % friendly)
print('inflation factor: %.1fx' % (friendly / indep))
assert friendly / indep > 5

print('\nCONCLUSION: SOC-20320 has no concrete problem, no measurable acceptance criterion, a tier')
print('requiring lab/in-silico stages that do not apply, and an unconstrained reviewer process that')
print('the submitter can steer. Any verdict is determined by unspecified reviewer choice and quorum.')
