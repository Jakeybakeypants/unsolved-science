import json

spec = {
    'id': 'SOC-20595',
    'title': 'Corporate engagements with startups: antecedents, models, and open questions for innovation management',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'statement': 'Peer-reviewed open frontier (2020, 36 citations) in Business & Management > Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20595',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    },
}

v = spec['verification']
crit = v['criteria'].lower()
stmt = spec['statement'].lower()

print('=== Check 1: statement contains no concrete problem ===')
title_specific = ['corporate', 'startup', 'startups', 'engagement', 'engagements', 'antecedents', 'models', 'questions']
hits = [t for t in title_specific if t in stmt]
print('title-specific tokens found in statement:', hits)
print('count =', len(hits), '(0 means no problem content beyond boilerplate)')
assert len(hits) == 0

print()
print('=== Check 2: criteria contain no measurable quantity ===')
tokens = crit.replace('/', ' ').replace(',', ' ').replace('.', ' ').split()
numeric = [t for t in tokens if any(ch.isdigit() for ch in t)]
metric_words = ['threshold', 'accuracy', 'error', 'p-value', 'effect', 'sample', 'dataset', 'rubric', 'score', 'kappa', 'n=']
metric_hits = [w for w in metric_words if w in crit]
print('numeric tokens in criteria:', numeric)
print('metric/rubric/dataset words in criteria:', metric_hits)
assert not numeric and not metric_hits

print()
print('=== Check 3: tier/domain/verifier mismatch ===')
lab_tier = 'lab' in v['tier']
social = spec['domain'] == 'Social Sciences'
print('tier demands lab stage:', lab_tier, '| domain is Social Sciences:', social)
print('verifier_repo is placeholder:', 'pending' in v['verifier_repo'])
print('lab stage bypassable via "or expert review":', ' or expert review' in crit)
assert lab_tier and social and 'pending' in v['verifier_repo'] and ' or expert review' in crit

print()
print('=== Check 4: the only predicate derivable from the criteria is gameable ===')

def criteria_derived_accept(sub):
    # Best-effort machine reading of the criteria: needs stage 1 (in-silico/analytical)
    # and stage 2 (lab confirmation or expert review). No observable, data, or metric is
    # defined, so only the presence of these labels can be tested.
    s = json.dumps(sub).lower()
    stage1 = ('in-silico' in s) or ('analytical' in s)
    stage2 = ('expert review' in s) or ('lab confirmation' in s)
    return stage1 and stage2

claim_a = {'claim': 'Corporate venture engagements INCREASE startup innovation output',
           'stage1': 'analytical screening done', 'stage2': 'expert review: approved'}
claim_b = {'claim': 'Corporate venture engagements DECREASE startup innovation output',
           'stage1': 'analytical screening done', 'stage2': 'expert review: approved'}
empty = {'claim': 'N/A', 'stage1': 'in-silico', 'stage2': 'expert review'}
res = [criteria_derived_accept(x) for x in (claim_a, claim_b, empty)]
print('contradictory claim A accepted:', res[0])
print('contradictory claim B accepted:', res[1])
print('content-free submission accepted:', res[2])
assert all(res)

print()
print('RESULT: %d/3 mutually contradictory or empty submissions pass the criteria-derived check;' % sum(res))
print('spec has 0 concrete problem tokens, 0 numeric/metric terms, a placeholder verifier and a lab tier for a non-lab domain.')
