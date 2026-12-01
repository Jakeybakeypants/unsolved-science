from fractions import Fraction
import hashlib

# Literal model of FORM-21943 verification.criteria:
# 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
# zero approximation'. The catalog entry names NO target quantity, theorem,
# instance, or expected value, and verifier_repo is 'verifiers/pending/form-21943'.
# So the only checkable content is: 'are the submitted exact claims true with
# zero approximation?'. Nothing ties the claims to the source paper.

def literal_exact_verifier(problem_id, payload):
    claims = payload.get('claims', [])
    if not claims:
        return False
    for lhs, rhs in claims:
        if Fraction(lhs) != Fraction(rhs):
            return False
    return True

# The source is a 2018 qualitative review: 'Technologies based on Artificial
# Intelligence: Open questions and fields for psychological research'.
# Its open questions are psychological/empirical, not exact-numeric/formal.

trivial = {'claims': [('1/2', '2/4'), ('3', '3')]}
print('Trivial payload accepted for FORM-21943:',
      literal_exact_verifier('FORM-21943', trivial))
assert literal_exact_verifier('FORM-21943', trivial)

# 1. Verdict is independent of problem id: the same payload passes for any problem.
for pid in ['FORM-21943', 'CS-0001', 'MATH-00001', 'PHYS-12345']:
    r = literal_exact_verifier(pid, trivial)
    print(' problem', pid, '->', r)
    assert r

# 2. Mutually contradictory research 'answers' are both accepted, since
#    the verifier cannot see the semantic content.
yes = {'claims': [('1', '1')], 'note': 'AI tech increases user trust'}
no = {'claims': [('2', '2')], 'note': 'AI tech decreases user trust'}
print('Contradictory notes both accepted:',
      literal_exact_verifier('FORM-21943', yes),
      literal_exact_verifier('FORM-21943', no))
assert literal_exact_verifier('FORM-21943', yes) and literal_exact_verifier('FORM-21943', no)

# 3. Unboundedly many distinct accepted payloads (no uniqueness / target).
accepted = set()
for n in range(1, 2001):
    p = {'claims': [(str(n), str(n)), (Fraction(n, 7), Fraction(2 * n, 14))]}
    if literal_exact_verifier('FORM-21943', p):
        accepted.add(hashlib.sha256(repr(p).encode()).hexdigest())
print('Distinct accepted payloads out of 2000:', len(accepted))
assert len(accepted) == 2000

# 4. A genuine research claim (empirical/psychological) is not even expressible.
empirical = {'claims': [(Fraction(37, 100), Fraction(0.37))]}
print('Empirical-style claim 0.37 vs float(0.37) accepted:',
      literal_exact_verifier('FORM-21943', empirical),
      '(rejected only because of binary float representation, not scientific content)')
assert not literal_exact_verifier('FORM-21943', empirical)

print('CONCLUSION: tier1_formal/exact_numeric_verifier on FORM-21943 is vacuous. '
      'Trivial identities pass, the verdict is problem-independent, and the '
      'psychological open questions cannot be encoded.')
