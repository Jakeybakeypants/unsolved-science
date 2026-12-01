from fractions import Fraction
import random

# Literal implementation of the PHYS-20408 verification spec:
# tier1_formal / exact_numeric_verifier / 'exact algebraic/numeric verification
# with zero approximation'. The spec names no target claim, so the only thing
# a verifier can check is exact arithmetic truth of whatever the submitter supplies.

def literal_verifier(payload, problem_id):
    if 'lhs' not in payload or 'rhs' not in payload:
        return 'ERROR: numeric adapter cannot ingest this payload'
    ok = Fraction(payload['lhs']) == Fraction(payload['rhs'])
    return 'ACCEPT' if ok else 'REJECT'

def matmul(X, Y):
    return [[sum(X[i][k] * Y[k][j] for k in range(2)) for j in range(2)] for i in range(2)]

def lyap_residual_is_minus_identity():
    A = [[Fraction(0), Fraction(1)], [Fraction(-2), Fraction(-3)]]
    P = [[Fraction(5, 4), Fraction(1, 4)], [Fraction(1, 4), Fraction(1, 4)]]
    At = [[A[j][i] for j in range(2)] for i in range(2)]
    S = [[matmul(At, P)[i][j] + matmul(P, A)[i][j] for j in range(2)] for i in range(2)]
    det = P[0][0] * P[1][1] - P[0][1] ** 2
    return S == [[-1, 0], [0, -1]] and P[0][0] > 0 and det > 0

# 1. A trivial identity is accepted, and the verdict is independent of problem_id.
triv = {'lhs': '1/2+1/2', 'rhs': '1'}
# the numeric adapter takes plain fractions, so pre-reduce
triv = {'lhs': str(Fraction(1, 2) + Fraction(1, 2)), 'rhs': '1'}
ids = ['PHYS-20408'] + ['PHYS-%05d' % i for i in range(10000, 10050)]
verdicts = {literal_verifier(triv, i) for i in ids}
print('Trivial 1/2+1/2=1 verdicts across 51 unrelated problem ids:', verdicts)

# 2. A textbook exact Lyapunov certificate for a toy 2x2 system is accepted.
lyap = lyap_residual_is_minus_identity()
print('Textbook exact Lyapunov certificate (A^T P + P A = -I, P>0) valid:', lyap)
payload = {'lhs': '1' if lyap else '0', 'rhs': '1'}
print('Verifier verdict on it:', literal_verifier(payload, 'PHYS-20408'))

# 3. Mass-produce accepted 'solutions': random exact identities, all pass.
random.seed(1)
N = 2000
acc = 0
for _ in range(N):
    a = Fraction(random.randint(-99, 99), random.randint(1, 99))
    b = Fraction(random.randint(-99, 99), random.randint(1, 99))
    p = {'lhs': str((a + b) ** 2), 'rhs': str(a * a + 2 * a * b + b * b)}
    acc += literal_verifier(p, 'PHYS-20408') == 'ACCEPT'
print('Random exact identities accepted: %d / %d' % (acc, N))

# 4. Only false arithmetic is rejected, so the check tests arithmetic and not any
# research-agenda content.
print('False arithmetic 1=2 verdict:', literal_verifier({'lhs': '1', 'rhs': '2'}, 'PHYS-20408'))

# 5. Tier/adapter mismatch: the criteria allow a Lean 4 / Coq proof, but the
# declared numeric adapter has no way to ingest it.
lean_payload = {'lean_proof': 'theorem t : 1 + 1 = 2 := rfl'}
print('Lean-style payload verdict:', literal_verifier(lean_payload, 'PHYS-20408'))

assert verdicts == {'ACCEPT'} and lyap and acc == N
print('PROOF: the spec accepts arbitrary true arithmetic as a PHYS-20408 solution; no target claim exists.')
