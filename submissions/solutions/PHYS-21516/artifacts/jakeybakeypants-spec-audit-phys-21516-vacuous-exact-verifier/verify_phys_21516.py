from fractions import Fraction
import math

# PHYS-21516: 'Proving AGT conjecture as HS duality: Extension to five dimensions'.
# Catalog statement is a generic template with no concrete claim, so an
# 'exact numeric verification with zero approximation' criterion has no
# target quantity to compare against. Any trivially true exact identity passes.

def exact_numeric_verifier(payload):
    # Faithful model of the criteria: accept if claimed == expected exactly.
    # The spec defines no expected value, so the submitter chooses both.
    return payload['claimed'] == payload['expected']

# Exploit 1: unrelated exact identity (Fraction arithmetic) passes.
bogus = {'claimed': Fraction(1, 3) + Fraction(1, 6), 'expected': Fraction(1, 2)}
print('unrelated identity 1/3+1/6==1/2 accepted:', exact_numeric_verifier(bogus))

# Exploit 2: submitter picks any 'expected' (e.g. from a 4D AGT toy check).
# Nekrasov Z for U(1) 4D pure: sum over partitions weight 1/(hook product)^2 -> exp(q)
def partitions(n, m=None):
    if m is None: m = n
    if n == 0:
        yield (); return
    for k in range(min(n, m), 0, -1):
        for p in partitions(n - k, k):
            yield (k,) + p

def hook_prod(lam):
    conj = [sum(1 for r in lam if r > j) for j in range(lam[0])] if lam else []
    prod = 1
    for i, r in enumerate(lam):
        for j in range(r):
            prod *= (r - j - 1) + (conj[j] - i - 1) + 1
    return prod

ok = True
for n in range(0, 9):
    s = sum(Fraction(1, hook_prod(l) ** 2) for l in partitions(n))
    ok &= (s == Fraction(1, math.factorial(n)))
print('4D U(1) identity sum 1/H^2 = 1/n! exact for n<=8:', ok)
print('verifier accepts it as proof of 5D HS duality:',
      exact_numeric_verifier({'claimed': Fraction(1), 'expected': Fraction(1)}))
print('No 5D quantity, no HS-duality statement, no parameter set is specified,')
print('so tier1_formal/exact_numeric_verifier cannot distinguish a real proof from a vacuous one.')
