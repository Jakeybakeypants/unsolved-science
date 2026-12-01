from fractions import Fraction
import json

SPEC = {
    'id': 'FORM-21954',
    'title': 'The Practical Investigation and Thinking of Online Discussion about Open Question in Discussion Areas of Advanced Mathematics MOOC Courses',
    'statement': 'Peer-reviewed open frontier (2014, 0 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'verifier_repo': 'verifiers/pending/form-21954',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'subfield': 'Artificial Intelligence & Machine Learning',
}

# 1. Does the spec contain ANY formal object (target quantity, claim, parameter, bound)?
formal_terms = ['theorem', 'conjecture', 'prove', 'lemma', 'integer', 'equation', 'bound',
                'polynomial', 'algorithm', 'complexity', 'matrix', 'graph', 'inequality',
                'identity', 'constant', 'sequence', 'optimal', 'threshold', 'accuracy', 'loss',
                'dataset', 'benchmark metric', 'minimum', 'maximum']
text = (SPEC['title'] + ' ' + SPEC['statement']).lower()
found = [t for t in formal_terms if t in text]
print('formal/quantitative terms found in title+statement:', found)
print('digits in title+statement that are problem parameters:',
      [c for c in SPEC['title'] if c.isdigit()], '(only the catalog metadata year/citations appear in the statement)')

# 2. Mock of the stated criterion: any exact, zero-approximation claim passes.
def exact_numeric_verifier(claim):
    # The criterion only demands exactness; it is not bound to any target quantity.
    return claim['lhs'] == claim['rhs']

def lucas_lehmer(p):
    m = (1 << p) - 1
    s = 4
    for _ in range(p - 2):
        s = (s * s - 2) % m
    return s

unrelated_claims = {
    'trivial 1/3+1/6 == 1/2': {'lhs': Fraction(1, 3) + Fraction(1, 6), 'rhs': Fraction(1, 2)},
    'sum 1..100 == 5050': {'lhs': sum(range(1, 101)), 'rhs': 5050},
    '2^61-1 Lucas-Lehmer residue == 0 (Mersenne prime)': {'lhs': lucas_lehmer(61), 'rhs': 0},
    '0 == 0': {'lhs': 0, 'rhs': 0},
}
all_pass = True
for name, c in unrelated_claims.items():
    ok = exact_numeric_verifier(c)
    all_pass &= ok
    print('PASS' if ok else 'FAIL', '-', name)
print('All unrelated exact claims accepted by tier1 criterion:', all_pass)

# 3. A single FALSE-but-approximate claim is rejected, showing the verifier only checks exactness, not relevance.
print('0.1+0.2 == 0.3 (float) accepted?', exact_numeric_verifier({'lhs': 0.1 + 0.2, 'rhs': 0.3}))

# 4. Tier/field mismatch evidence
print('verifier_repo is placeholder:', 'pending' in SPEC['verifier_repo'])
edu_terms = ['investigation', 'online discussion', 'mooc', 'courses', 'thinking', 'practical']
print('empirical/education terms in title:', [t for t in edu_terms if t in SPEC['title'].lower()])
print('title mentions machine learning / AI:', any(t in SPEC['title'].lower() for t in ['machine learning', 'neural', 'artificial intelligence']))

verdict = (not found) and all_pass and ('pending' in SPEC['verifier_repo'])
print(json.dumps({'vacuous_tier1_spec': verdict}))
assert verdict
