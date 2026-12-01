from fractions import Fraction
import random

# Verbatim relevant fields of the FORM-21852 catalog entry
SPEC = {
    'id': 'FORM-21852',
    'title': 'The French National 3D Data Repository for Humanities: Features, Feedback and Open Questions',
    'subfield': 'Databases & Information Retrieval',
    'statement': ('Peer-reviewed open frontier (2022, 2 citations) in Computer Science > '
                  'Databases & Information Retrieval. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'verification': {
        'tier': 'tier1_formal',
        'adapter': 'exact_numeric_verifier',
        'verifier_repo': 'verifiers/pending/form-21852',
        'criteria': ('Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification '
                     'with zero approximation, submitted via reproducible PR.'),
    },
}

# 1. The spec defines no target quantity, input schema, or acceptance predicate.
schema_keys = {'target', 'quantity', 'input_schema', 'expected', 'theorem', 'bound', 'instance'}
found = schema_keys & set(SPEC['verification']) & set(SPEC)
print('machine-checkable target fields present in spec:', sorted(found) or 'NONE')
print('verifier_repo is a pending placeholder:', 'pending' in SPEC['verification']['verifier_repo'])

# 2. Faithful implementation of the only acceptance rule the criteria state:
#    exact (zero-approximation) numeric equality of a submitted claim.
#    Note that the problem id / paper content never enters the decision.
def criteria_verifier(problem_id, payload):
    return Fraction(payload['lhs']) == Fraction(payload['rhs'])

# Unrelated trivial identities (nothing to do with 3D humanities repositories)
trivial = [
    {'lhs': '1/2', 'rhs': '1/2'},
    {'lhs': str(Fraction(1, 2) + Fraction(1, 3)), 'rhs': '5/6'},
    {'lhs': str(sum(Fraction(1, 2**k) for k in range(1, 21))), 'rhs': str(1 - Fraction(1, 2**20))},
]
for p in trivial:
    print('FORM-21852 accepts', p, '->', criteria_verifier('FORM-21852', p))

# 3. The same payloads are accepted for ANY problem id: the verdict is
#    independent of the problem, so a pass carries no information about it.
other_ids = ['FORM-00001', 'MATH-00001', 'PHYS-12345', 'FORM-21852']
verdicts = {pid: all(criteria_verifier(pid, p) for p in trivial) for pid in other_ids}
print('verdict identical across unrelated problem ids:', verdicts)

# 4. Mass gaming: 2000 random exact rational identities all pass on FORM-21852.
random.seed(0)
pass_count = 0
for _ in range(2000):
    a, b, c, d = (random.randint(1, 10**6) for _ in range(4))
    lhs = Fraction(a, b) + Fraction(c, d)
    rhs = Fraction(a * d + b * c, b * d)
    pass_count += criteria_verifier('FORM-21852', {'lhs': str(lhs), 'rhs': str(rhs)})
print('random trivial identities accepted:', pass_count, '/ 2000')

# 5. Sanity: a false claim is rejected, so the pass-set is non-trivially all true identities,
#    which is exactly the problem: it is a set unrelated to the source paper.
print('false claim rejected:', not criteria_verifier('FORM-21852', {'lhs': '1/2', 'rhs': '1/3'}))

assert pass_count == 2000 and all(verdicts.values()) and not found
print('PROOF: tier1_formal/exact_numeric_verifier accepts any true arithmetic identity for FORM-21852; '
      'the paper (a descriptive repository/data-curation report) yields no formal or exact-numeric statement.')
