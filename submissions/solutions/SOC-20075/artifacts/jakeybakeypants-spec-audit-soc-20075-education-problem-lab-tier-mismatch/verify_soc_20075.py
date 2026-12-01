import random
import math

spec = {
    'id': 'SOC-20075',
    'title': 'The design of statements and the (re)formulation and resolution of open problems that address issues of social relevance with the use of digital technologies in the initial formation of Mathematics teachers',
    'domain': 'Social Sciences',
    'field': 'Education',
    'subfield': 'STEM Education',
    'statement': 'Peer-reviewed open frontier (2019, 2 citations) in Education > STEM Education. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20075',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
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

print('=== CHECK 1: no measurable acceptance quantity in statement + criteria ===')
quant_terms = ['threshold', 'metric', 'accuracy', 'pvalue', 'p', 'error', 'tolerance', 'dataset',
               'seed', 'sample', 'effect', 'score', 'rubric', 'baseline', 'rate', 'interval',
               'cohort', 'instrument', 'hypothesis', 'theorem', 'bound']
w = words(spec['statement'] + ' ' + spec['criteria'])
hits = [t for t in quant_terms if t in w]
print('quantitative/identifiability terms found:', hits, '-> count =', len(hits))
digits = [t for t in w if t.isdigit()]
print('numeric tokens (all non-acceptance: year/citation count):', digits)
assert len(hits) == 0

print('\n=== CHECK 2: statement carries zero problem content (pure template) ===')
title_content = set(words(spec['title'])) - set(['the', 'of', 'and', 'that', 'with', 'in', 'to', 'a', 'use', 'on'])
stmt_words = set(words(spec['statement']))
overlap = sorted(title_content & stmt_words)
print('title content words:', len(title_content), ' overlap with statement:', overlap)
template = 'Peer-reviewed open frontier ({y}, {c} citations) in {f} > {s}. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
rebuilt = template.format(y=2019, c=2, f='Education', s='STEM Education')
print('statement == template(Education, STEM Education):', rebuilt == spec['statement'])
other = template.format(y=2019, c=2, f='Condensed Matter', s='Superconductivity')
print('same template for unrelated physics paper:', other)
assert rebuilt == spec['statement']
assert 'mathematics' not in stmt_words and 'teachers' not in stmt_words

print('\n=== CHECK 3: tier/criteria mismatch with domain ===')
crit = words(spec['criteria'])
print('criteria demand lab/in-silico stage:', 'lab' in crit, 'silico' in crit)
print('domain/field:', spec['domain'], '/', spec['field'], '-> no wet lab, no simulator, no formal object defined')
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])
print('stage-2 is "lab confirmation OR expert review": lab branch is optional/vacuous, leaving unspecified human opinion')

print('\n=== CHECK 4: spec-literal verifier accepts anything, incl. contradictory claims ===')

def spec_literal_verifier(payload):
    # Stage 1: 'reproducible in-silico / analytical screening' -> only requirement: script is deterministic
    f = payload['screening_fn']
    s1 = (f(7) == f(7))
    # Stage 2: 'lab confirmation or expert review' -> only requirement: a reviewer flag is present
    s2 = bool(payload.get('review_or_lab'))
    return s1 and s2

rng = random.Random(0)
claims_pos = 'Digital technology improves problem-posing competence of pre-service math teachers'
claims_neg = 'Digital technology degrades problem-posing competence of pre-service math teachers'

def make_payload(claim, junk):
    const = junk
    return {'claim': claim, 'screening_fn': (lambda seed, c=const: c), 'review_or_lab': 'expert_review'}

N = 1000
accepted = 0
for i in range(N):
    junk = rng.random()
    claim = rng.choice([claims_pos, claims_neg, 'Nothing', 'x' * rng.randint(0, 50)])
    if spec_literal_verifier(make_payload(claim, junk)):
        accepted += 1
print('random junk/constant payloads accepted: %d/%d (%.1f%%)' % (accepted, N, 100.0 * accepted / N))
assert accepted == N

p1 = spec_literal_verifier(make_payload(claims_pos, 0.0))
p2 = spec_literal_verifier(make_payload(claims_neg, 0.0))
print('claim accepted:', p1, '| exact opposite claim accepted:', p2)
assert p1 and p2

# Replace the reviewer flag by empty -> only gate is a self-asserted string
bad = make_payload(claims_pos, 1.0)
bad['review_or_lab'] = 'self-declared'
print('self-declared review accepted:', spec_literal_verifier(bad))
assert spec_literal_verifier(bad)

print('\nCONCLUSION: SOC-20075 has no concrete problem, no identifiable observable, and a lab/in-silico tier')
print('that cannot apply to the educational-design topic; criteria are satisfiable by constant outputs and by')
print('mutually contradictory claims, so verification collapses to unconstrained self-asserted review.')
