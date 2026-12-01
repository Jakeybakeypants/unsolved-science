from fractions import Fraction
import random

# PHYS-20595 verification.criteria, read literally:
# 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero
# approximation'. The spec names no target quantity, no theorem statement, no
# input schema, no reference value and no link to the source paper (an ISPRS
# Annals paper describing an Earth Observation data centre). The only
# machine-checkable content is 'exact equality, zero approximation'.
# The function below is the most faithful possible implementation of that text.

def literal_exact_numeric_verifier(problem_id, payload):
    # problem_id is accepted but cannot influence the verdict: the spec
    # defines no problem-specific target to compare against.
    return Fraction(payload['lhs']) == Fraction(payload['rhs'])

random.seed(0)

def trivial_identity():
    a, b, c, d = [random.randint(1, 10**6) for _ in range(4)]
    lhs = Fraction(a, b) + Fraction(c, d)
    rhs = Fraction(a * d + b * c, b * d)
    return {'lhs': str(lhs), 'rhs': str(rhs)}

N = 1000
payloads = [trivial_identity() for _ in range(N)]
payloads.append({'lhs': '0', 'rhs': '0'})  # degenerate 0 = 0
ids = ['PHYS-20595', 'PHYS-00001', 'MATH-99999', 'CS-0001']

print('Literal exact_numeric_verifier on', len(payloads), 'trivial identities per problem id')
for pid in ids:
    acc = sum(literal_exact_numeric_verifier(pid, p) for p in payloads)
    print(' ', pid, 'accepted', acc, '/', len(payloads))
    assert acc == len(payloads)

# A verdict that is the same for an Oceanography/EO-data-centre problem and for
# unrelated problems means the verifier does not check the problem at all.
verdicts = {pid: tuple(literal_exact_numeric_verifier(pid, p) for p in payloads[:50]) for pid in ids}
assert len(set(verdicts.values())) == 1
print('Verdict vector identical across all problem ids: verifier is problem-agnostic')

# Secondary ambiguity: 'zero approximation' is undefined for the numeric type.
print('float 0.1+0.2 == 0.3 ->', (0.1 + 0.2) == 0.3, '(float equality rejects a true identity)')
print('Fraction 1/10+2/10 == 3/10 ->', Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10))
print('abs-tolerance 1e-9 accepts false claim 1.0 == 1.0+1e-12 ->', abs(1.0 - (1.0 + 1e-12)) < 1e-9)

# Tier/adapter mismatch: tier1_formal asks for Lean/Coq proofs, but the declared
# adapter is a numeric verifier. A Lean proof such as 'example : 1 + 1 = 2 := rfl'
# meets the criteria text and cannot be routed to an exact_numeric_verifier.
print('Tier/adapter mismatch: criteria allow Lean/Coq proofs, adapter only checks numbers; no theorem is fixed.')
print('RESULT: any trivially true exact identity satisfies the literal criteria for PHYS-20595.')
