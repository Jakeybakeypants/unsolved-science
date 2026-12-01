from fractions import Fraction
from math import isqrt

# Model of the verifier contract in FORM-21010:
#   adapter  = exact_numeric_verifier
#   criteria = 'exact algebraic/numeric verification with zero approximation'
# The catalog entry gives no target statement, no payload schema and no
# quantifier scope, so the only checkable contract is: every exact
# identity in the payload holds with zero approximation.

def exact_numeric_verifier(payload):
    for lhs, rhs in payload['identities']:
        if Fraction(lhs) != Fraction(rhs):
            return False
    return True

def is_prime(n):
    if n < 2:
        return False
    for d in range(2, isqrt(n) + 1):
        if n % d == 0:
            return False
    return True

print('=== Exploit 1: vacuous payload passes (no target statement is bound) ===')
vacuous = {'claim': 'solves FORM-21010', 'identities': [(1 + 1, 2)]}
print('accepted:', exact_numeric_verifier(vacuous))

print('=== Exploit 2: unrelated problem payload passes ===')
unrelated = {'claim': 'resolves an Ibn al-Khawwam problem',
             'identities': [(Fraction(1, 3) + Fraction(1, 6), Fraction(1, 2))]}
print('accepted:', exact_numeric_verifier(unrelated))

print('=== Exploit 3: finite exact check certifies a FALSE universal claim ===')
# Claim: n^2 + n + 41 is prime for ALL n >= 0 (Euler polynomial).
N = 40
ident = [(1 if is_prime(n * n + n + 41) else 0, 1) for n in range(N)]
payload = {'claim': 'for all n>=0, n^2+n+41 is prime', 'identities': ident}
print('identities checked exactly (n=0 to 39):', len(ident))
print('accepted by exact verifier:', exact_numeric_verifier(payload))
n = 40
print('counterexample n=40: value =', n * n + n + 41, '=', 41, '*', (n * n + n + 41) // 41,
      '-> prime?', is_prime(n * n + n + 41))

assert exact_numeric_verifier(vacuous)
assert exact_numeric_verifier(unrelated)
assert exact_numeric_verifier(payload) and not is_prime(1681)

print('=== Tier/adapter mismatch ===')
print('tier1_formal promises a machine-checked proof, but the named adapter')
print('only compares exact values. A Lean/Coq proof has no input channel,')
print('and an exact numeric spot-check of a universal claim is accepted as proof.')
print('RESULT: three semantically unrelated or false payloads pass the contract.')
