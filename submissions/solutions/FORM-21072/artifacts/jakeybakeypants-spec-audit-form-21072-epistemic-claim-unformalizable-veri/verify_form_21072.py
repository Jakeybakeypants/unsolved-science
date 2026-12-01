import hashlib

# FORM-21072: statements about decidable sets X of N whose content depends on
# 'current knowledge about X'. The verifier is tier1_formal / exact_numeric_verifier
# ('Lean/Coq proof OR exact numeric verification with zero approximation').
# Claim: (a) the catalog entry gives no formal target, (b) any exact finite numeric
# check cannot separate a decidable set that is provably bounded from one whose
# boundedness is an open problem, so the 'numeric' branch is trivially gameable.

N = 200000
sieve = bytearray([1]) * (N + 1)
sieve[0] = sieve[1] = 0
for i in range(2, int(N ** 0.5) + 1):
    if sieve[i]:
        for j in range(i * i, N + 1, i):
            sieve[j] = 0
primes = [i for i in range(2, N + 1) if sieve[i]]

def goldbach_fails(n):
    # decidable: finite search over primes p <= n/2
    for p in primes:
        if p > n // 2:
            break
        if sieve[n - p]:
            return False
    return True

# Two decidable sets with DIFFERENT presentations:
# X1 = empty set: provably bounded (finite), known to be so.
# X2 = {even n >= 4 : n is not a sum of two primes}: Goldbach counterexamples.
#      'X2 is finite' / 'X2 is empty' is an open problem.
def in_X1(n):
    return False

def in_X2(n):
    return n >= 4 and n % 2 == 0 and goldbach_fails(n)

def exact_numeric_verifier(member, claimed_bound, B):
    # mimics 'exact numeric verification with zero approximation':
    # exhaustively checks the claim 'X subset [0, claimed_bound]' on [0, B].
    for n in range(claimed_bound + 1, B + 1):
        if member(n):
            return False, n
    return True, None

B = N
ext1 = [n for n in range(B + 1) if in_X1(n)]
ext2 = [n for n in range(B + 1) if in_X2(n)]
h1 = hashlib.sha256(repr(ext1).encode()).hexdigest()[:16]
h2 = hashlib.sha256(repr(ext2).encode()).hexdigest()[:16]
print('extension of X1 on [0,%d]: %d elements, hash %s' % (B, len(ext1), h1))
print('extension of X2 on [0,%d]: %d elements, hash %s' % (B, len(ext2), h2))
assert ext1 == ext2 and h1 == h2
print('Finite exact data cannot distinguish X1 (bound known) from X2 (bound open).')

ok1, w1 = exact_numeric_verifier(in_X1, 3, B)
ok2, w2 = exact_numeric_verifier(in_X2, 3, B)
print('verifier accepts bound 3 for X1:', ok1, '| for X2 (Goldbach set):', ok2)
assert ok1 and ok2
print('The verifier PASSES the unproven claim "X2 subset [0,3]" (i.e. Goldbach) with zero approximation.')

# The target property K_t(X) = 'a bound for X is derivable from knowledge at time t'
# is a function of (program presentation, time t), not of the extension of X.
# Two extensionally identical sets get different truth values, so no verifier that
# only receives a numeric/extensional artifact, or a Lean theorem about the set
# itself, can check it.
knowledge_t = {'X1': True, 'X2': False}  # status of 'bound is known'
print('Same extension, different epistemic status:', knowledge_t)
print('RESULT: spec admits a vacuous numeric pass; criteria cannot express the target property.')
