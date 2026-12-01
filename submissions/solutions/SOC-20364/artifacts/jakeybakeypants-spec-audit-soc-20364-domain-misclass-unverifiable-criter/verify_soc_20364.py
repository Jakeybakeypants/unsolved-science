import difflib
import re

spec = {
    'id': 'SOC-20364',
    'title': 'Grand Opportunities: Strategies for Addressing Grand Challenges in Organismal Animal Biology',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': 'Peer-reviewed open frontier (2011, 13 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20364',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

def toks(s):
    return set(re.findall(r'[a-z]+', s.lower()))

STOP = {'in', 'of', 'and', 'for', 'the', 'a', 'to'}

# 1. Title vs classification: zero shared content words
title_t = toks(spec['title']) - STOP
class_t = toks(spec['domain'] + ' ' + spec['field'] + ' ' + spec['subfield']) - STOP
shared = title_t & class_t
print('title tokens      :', sorted(title_t))
print('classification tok:', sorted(class_t))
print('shared tokens     :', sorted(shared))

bio_words = {'organismal', 'animal', 'biology'}
print('biology words in title:', sorted(bio_words & title_t))
print('biology words in domain/field/subfield:', sorted(bio_words & class_t))
assert len(shared) == 0
assert bio_words <= title_t and not (bio_words & class_t)

# Probable cause: lexical near-miss organismal vs organizational
r = difflib.SequenceMatcher(None, 'organismal', 'organizational').ratio()
print('similarity(organismal, organizational) = %.3f' % r)
assert r > 0.5

# 2. Statement carries no problem content: no title-specific content words
stmt_t = toks(spec['statement'])
print('title content words appearing in statement:', sorted(title_t & stmt_t))
assert not (bio_words & stmt_t)

# 3. Criteria contain no measurable acceptance threshold
nums = re.findall(r'\d+(?:\.\d+)?', spec['criteria'])
print('numeric thresholds in criteria:', nums)
assert nums == []

# 4. Literal spec-derived checker: required phrases extracted from the criteria
required = ['in-silico', 'analytical', 'screening', 'experimental', 'lab', 'expert review']

def literal_checker(text):
    t = text.lower()
    return all(k in t for k in required)

sub_hr = ('Our in-silico analytical screening of employee turnover, followed by experimental '
          'lab confirmation and expert review, solves the problem for HR departments.')
sub_animal = ('Our in-silico analytical screening of comparative organismal physiology, followed by '
              'experimental lab confirmation and expert review, addresses animal biology grand challenges.')
sub_empty = 'in-silico analytical screening experimental lab expert review'
res = {n: literal_checker(s) for n, s in [('hr', sub_hr), ('animal', sub_animal), ('keyword_salad', sub_empty)]}
print('literal criteria checker results:', res)
assert all(res.values())

# 5. Tier / adapter / verifier mismatch
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])
print('tier requires lab confirmation but source is a perspective article (no protocol, assay, or dataset defined)')
assert 'pending' in spec['verifier_repo']
print('PROOF COMPLETE: domain misclassified; statement empty; criteria content-free and gameable')
