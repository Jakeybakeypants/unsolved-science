import string

spec = {
    'id': 'SOC-20091',
    'title': 'An Industry and Government Perspective on Challenges and Open Problems in Signal Processing [SP Forum]',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Entrepreneurship & Innovation',
    'publication_year': 2019,
    'cited_by_count': 1,
    'statement': 'Peer-reviewed open frontier (2019, 1 citations) in Business & Management \u203a Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

def words(s):
    s = s.lower().translate(str.maketrans('', '', string.punctuation))
    return set(s.split())

print('=== Check 1: statement carries no problem-specific content ===')
topic = {'signal', 'processing', 'industry', 'government', 'forum', 'perspective', 'challenges'}
overlap = topic & words(spec['statement'])
print('topic words from title found in statement:', sorted(overlap))
template = ('Peer-reviewed open frontier ({y}, {c} citations) in {f} \u203a {s}. '
            'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.')
regen = template.format(y=spec['publication_year'], c=spec['cited_by_count'],
                        f=spec['field'], s=spec['subfield'])
print('statement regenerated from (year, cites, field, subfield) alone:', regen == spec['statement'])
assert regen == spec['statement'] and not overlap

print('\n=== Check 2: domain/field mismatch (keyword score) ===')
eng = {'signal', 'processing', 'sensing', 'radar', 'filter', 'spectrum', 'wireless'}
biz = {'entrepreneurship', 'innovation', 'startup', 'management', 'venture', 'marketing'}
tw = words(spec['title'])
print('engineering keywords in title:', len(eng & tw), '| business/entrepreneurship keywords:', len(biz & tw))
print('assigned domain/field:', spec['domain'], '/', spec['field'])
assert len(eng & tw) > len(biz & tw)

print('\n=== Check 3: criteria contain no measurable predicate ===')
digits = sum(ch.isdigit() for ch in spec['criteria'])
metric_words = {'threshold', 'error', 'accuracy', 'snr', 'bound', 'p-value', 'tolerance', 'dataset', 'baseline'}
print('digits in criteria:', digits, '| metric words:', sorted(metric_words & words(spec['criteria'])))
assert digits == 0

print('\n=== Check 4: literal two-stage verifier accepts contradictory and null submissions ===\n')

def stage1_reproducible(fn):
    # 'reproducible in-silico / analytical screening' -> same output on two runs
    return fn() == fn()

def stage2_review(attestation):
    # 'experimental lab confirmation OR expert review'; criteria define no reviewer identity,
    # rubric, or ground truth, and compute runs on contributor_local, so a flag is all there is.
    return bool(attestation.get('expert_review') or attestation.get('lab_confirmation'))

subs = [
    ('claim: spectrum sharing is THE open problem', lambda: 'spectrum sharing', {'expert_review': True}),
    ('claim: spectrum sharing is NOT an open problem', lambda: 'not spectrum sharing', {'expert_review': True}),
    ('null: constant string, no claim at all', lambda: 'x', {'expert_review': True}),
    ('empty: returns None, no problem addressed', lambda: None, {'lab_confirmation': True}),
]
passed = 0
for name, fn, att in subs:
    ok = stage1_reproducible(fn) and stage2_review(att)
    passed += ok
    print(f'{name:55s} -> PASS={ok}')
print(f'{passed}/{len(subs)} submissions pass, including mutually contradictory and empty ones')
assert passed == len(subs)

print('\nlab-confirmation stage applicable? source is a magazine perspective article (no experiment),')
print('tier=', spec['tier'], ' adapter=', spec['adapter'], ' -> OR-branch makes the lab stage vacuous')
print('RESULT: spec has no problem, no observable, no threshold; verification is non-falsifiable.')
