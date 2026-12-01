from fractions import Fraction
import json

spec = {
    'id': 'FORM-21515',
    'title': 'Tackling the Grand Challenge of Algorithmic Opacity Through Principled Robust Action',
    'statement': 'Peer-reviewed open frontier (2021, 6 citations) in Computer Science \u203a Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier1_formal',
        'adapter': 'exact_numeric_verifier',
        'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    },
}

statement = spec['statement'].lower()
title = spec['title'].lower()

# 1. Subject terms of the title never appear in the statement.
subject_terms = ['opacity', 'robust', 'algorithmic', 'transparen', 'explain']
in_title = [t for t in subject_terms if t in title]
in_statement = [t for t in subject_terms if t in statement]
print('subject terms found in title    :', in_title)
print('subject terms found in statement:', in_statement)
assert 'opacity' in in_title and 'robust' in in_title
assert in_statement == []

# 2. The statement defines no mathematical object, relation or quantifier.
math_chars = set('=<>^+*/') | set(['\u2200', '\u2203', '\u2211', '\u222b', '\u2264', '\u2265'])
n_math = sum(1 for c in statement if c in math_chars)
print('relation/quantifier/operator characters in statement:', n_math)
assert n_math == 0

# 3. Model of the verifier as specified: it only sees the criteria text and a payload.
# It accepts any exact (zero-approximation) true identity. Nothing ties the
# payload to the problem.
def exact_numeric_verifier(problem_spec, payload):
    lhs = Fraction(payload['lhs_num'], payload['lhs_den'])
    rhs = Fraction(payload['rhs_num'], payload['rhs_den'])
    return lhs == rhs  # exact rational equality, zero approximation

trivial_payloads = [
    {'lhs_num': 1, 'lhs_den': 2, 'rhs_num': 2, 'rhs_den': 4},    # 1/2 == 2/4
    {'lhs_num': 7, 'lhs_den': 3, 'rhs_num': 14, 'rhs_den': 6},   # 7/3 == 14/6
    {'lhs_num': 0, 'lhs_den': 1, 'rhs_num': 0, 'rhs_den': 9},    # 0 == 0
]

other_spec = {
    'id': 'FORM-00001-unrelated',
    'title': 'Any other title',
    'statement': 'Anything',
    'verification': spec['verification'],
}

results = []
for p in trivial_payloads:
    a = exact_numeric_verifier(spec, p)
    b = exact_numeric_verifier(other_spec, p)
    results.append((a, b))
    print('payload', p, '-> FORM-21515 accepted:', a, '| unrelated problem accepted:', b)

assert all(a and b for a, b in results)

# 4. A false identity is rejected, so the verifier is non-vacuous but still unbound.
bad = {'lhs_num': 1, 'lhs_den': 3, 'rhs_num': 33, 'rhs_den': 100}
assert exact_numeric_verifier(spec, bad) is False

# 5. The result does not depend on the problem spec: same verdict for 100 random-ish specs.
verdicts = set()
for i in range(100):
    s = dict(spec)
    s['id'] = 'FORM-%05d' % i
    s['title'] = 'title %d' % i
    verdicts.add(exact_numeric_verifier(s, trivial_payloads[0]))
print('distinct verdicts across 100 different problem specs:', len(verdicts))
assert verdicts == {True}

print(json.dumps({
    'tier': spec['verification']['tier'],
    'adapter': spec['verification']['adapter'],
    'formal_claim_in_statement': False,
    'trivial_exact_identity_accepted': True,
    'verdict_depends_on_problem': False,
}))
print('PROOF: tier1 exact verification is satisfiable by a problem-independent trivial identity; the spec binds no formal claim to FORM-21515.')
