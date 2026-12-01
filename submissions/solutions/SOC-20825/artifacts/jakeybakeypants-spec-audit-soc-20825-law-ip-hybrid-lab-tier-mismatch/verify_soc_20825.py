import re

spec = {
    'title': 'What Kind of Use is this? Open Questions after ONEL/OMEL',
    'domain': 'Social Sciences',
    'field': 'Law',
    'subfield': 'Intellectual Property Law',
    'statement': 'Peer-reviewed open frontier (2013, 0 citations) in Law \u203a Intellectual Property Law. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20825',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

def toks(s):
    return set(re.findall(r'[a-z]+', s.lower()))

stop = {'what', 'kind', 'of', 'use', 'is', 'this', 'open', 'questions', 'after'}
title_terms = toks(spec['title']) - stop
stmt_terms = toks(spec['statement'])
print('distinctive title terms:', sorted(title_terms))
print('title terms present in statement:', sorted(title_terms & stmt_terms))
print('overlap count:', len(title_terms & stmt_terms))

# 1. Template invariance: swap the field and the statement is unchanged in structure.
tmpl = 'Peer-reviewed open frontier (2013, 0 citations) in {f} \u203a {s}. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
alt = tmpl.format(f='Chemistry', s='Organic Synthesis')
skeleton = lambda t: re.sub(r'in .*? \u203a .*?\.', 'in X.', t)
print('statement is a pure template (identical skeleton across fields):', skeleton(alt) == skeleton(spec['statement']))

# 2. Tier/criteria mismatch: stage 2 requires wet-lab confirmation, impossible for a law-doctrine question.
lab_words = {'lab', 'experimental', 'in', 'silico'}
crit = toks(spec['criteria'])
print('lab/in-silico words in criteria:', sorted(crit & {'lab', 'experimental', 'silico'}))
lab_domains = {'Life Sciences', 'Chemistry', 'Physics', 'Medicine'}
print('domain admits lab stage:', spec['domain'] in lab_domains)

# 3. No machine-checkable acceptance predicate: no numbers, thresholds or schema in criteria.
nums = re.findall(r'\d+(?:\.\d+)?', spec['criteria'])
print('numeric thresholds in criteria:', len(nums))
print('verifier is pending placeholder:', 'pending' in spec['verifier_repo'])

# 4. Gaming: 'expert review' is an OR branch, so any unfalsifiable prose passes stage 2.
branches = re.split(r'\bor\b', spec['criteria'])
print('alternative acceptance branches:', len(branches), '-> last branch is unbounded expert review')

flaws = [
    len(title_terms & stmt_terms) == 0,
    skeleton(alt) == skeleton(spec['statement']),
    spec['domain'] not in lab_domains,
    len(nums) == 0,
    'pending' in spec['verifier_repo'],
]
print('FLAWS CONFIRMED:', sum(flaws), 'of', len(flaws))
assert all(flaws)
