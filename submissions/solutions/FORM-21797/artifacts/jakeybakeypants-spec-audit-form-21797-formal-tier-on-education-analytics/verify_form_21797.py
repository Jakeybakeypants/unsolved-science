from fractions import Fraction
import random

# Relevant part of the FORM-21797 catalog entry
spec = {
    'id': 'FORM-21797',
    'title': 'Data Analytics in Higher Education: Key Concerns and Open Questions',
    'domain': 'Formal Sciences',
    'subfield': 'Artificial Intelligence & Machine Learning',
    'statement': 'Peer-reviewed open frontier (2016, 12 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier1_formal',
        'adapter': 'exact_numeric_verifier',
        'verifier_repo': 'verifiers/pending/form-21797',
        'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    },
}

# 1) Fields a verifier would need in order to bind a submission to the problem.
needed = ['target_claim', 'input_schema', 'quantity_definition', 'dataset', 'acceptance_predicate']
present = [k for k in needed if k in spec or k in spec['verification']]
print('binding fields required:', len(needed), '| present in spec:', len(present))

# 2) The only checkable content is the criteria text: exact arithmetic, zero approximation.
def criteria_as_written(sub):
    # accepts any exact-arithmetic identity; nothing ties it to the problem
    return Fraction(sub['lhs']) == Fraction(sub['rhs'])

trivial = {'lhs': '2/4', 'rhs': '1/2'}
print('trivial identity 2/4 == 1/2 accepted as FORM-21797 solution:', criteria_as_written(trivial))

random.seed(0)
passed = 0
N = 1000
for _ in range(N):
    a = random.randint(1, 10**6)
    b = random.randint(1, 10**6)
    sub = {'lhs': str(Fraction(a * b, b)), 'rhs': str(a)}
    passed += criteria_as_written(sub)
print('random unrelated tautologies accepted: %d/%d' % (passed, N))

# 3) Any real learning-analytics/higher-education question is empirical (rates, models, policy).
# Under 'zero approximation' the honest float estimate is rejected, while a trivial claim passes.
est = 0.1  # e.g. an estimated dropout rate
print('honest empirical estimate 0.1 equals exact 1/10 under zero approximation:', Fraction(est) == Fraction(1, 10))

assert len(present) == 0 and criteria_as_written(trivial) and passed == N
print('RESULT: tier1_formal/exact_numeric_verifier is not bound to the problem. Trivial claims pass, empirical content cannot.')
