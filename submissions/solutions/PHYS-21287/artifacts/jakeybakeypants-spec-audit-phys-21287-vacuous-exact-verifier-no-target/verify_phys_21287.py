from fractions import Fraction
import random

# Literal implementation of PHYS-21287 verification.criteria:
# 'exact algebraic/numeric verification with zero approximation'.
# The spec supplies NO target quantity, NO claim schema, NO reference value,
# and NO link to the source paper (causal set theory and cosmology).

def literal_verifier(payload):
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs


def chain_causet_relation_count(n):
    # n-element chain causal set: build covering relations, then transitive closure
    below = {i: set() for i in range(n)}
    for i in range(1, n):
        below[i] = below[i - 1] | {i - 1}
    return sum(len(s) for s in below.values())


print('=== PHYS-21287 spec audit repro ===')

# 1. Trivial payload unrelated to cosmology is accepted.
p1 = {'lhs': '1/3 + 0', 'rhs': '1/3'}
# Fraction cannot parse expressions, so use a plain identity form.
p1 = {'lhs': str(Fraction(1, 3) + Fraction(2, 3)), 'rhs': '1'}
r1 = literal_verifier(p1)
print('1. trivial identity 1/3+2/3=1 ->', 'ACCEPTED' if r1 else 'rejected')

# 2. A true but textbook causal-set fact (relations in an n-chain = n(n-1)/2)
# is also accepted. It does not address any open cosmology question.
all_ok = True
for n in range(1, 60):
    c = chain_causet_relation_count(n)
    all_ok &= literal_verifier({'lhs': str(c), 'rhs': str(Fraction(n * (n - 1), 2))})
print('2. chain-causet relation counts n=1..59 ->', 'ALL ACCEPTED' if all_ok else 'some rejected')

# 3. Unbounded family of passing payloads: 2000 random rational identities.
rng = random.Random(0)
pass_count = 0
for _ in range(2000):
    a, c = rng.randint(-50, 50), rng.randint(-50, 50)
    b, d = rng.randint(1, 50), rng.randint(1, 50)
    lhs = Fraction(a, b) + Fraction(c, d)
    rhs = Fraction(a * d + c * b, b * d)
    pass_count += literal_verifier({'lhs': str(lhs), 'rhs': str(rhs)})
print('3. random rational identities accepted: %d / 2000' % pass_count)

# 4. 'Zero approximation' is ambiguous: verdict depends on input encoding.
exact_from_string = Fraction('0.1') == Fraction(1, 10)
exact_from_float = Fraction(0.1) == Fraction(1, 10)
print('4. Fraction("0.1")==1/10 ->', exact_from_string, '; Fraction(0.1)==1/10 ->', exact_from_float)

# 5. The paper's headline quantities (Lambda ~ V^(-1/2), Everpresent Lambda
# fluctuations) are order-of-magnitude, stochastic estimates; no exact rational
# target exists. Show that sqrt of a non-square is irrational, so an exact
# rational check of Lambda ~ 1/sqrt(V) is impossible without a specified encoding.
import math
V = 10 ** 241  # about (Hubble 4-volume / Planck 4-volume) ~ 10^240, order of magnitude only
root = math.isqrt(V)
print('5. 1/sqrt(V) with V=10^241 exactly representable as rational?', root * root == V)

assert r1 and all_ok and pass_count == 2000
assert exact_from_string and not exact_from_float
assert root * root != V
print('RESULT: verifier accepts arbitrary vacuous claims; the spec fixes no target, tolerance, or encoding.')
