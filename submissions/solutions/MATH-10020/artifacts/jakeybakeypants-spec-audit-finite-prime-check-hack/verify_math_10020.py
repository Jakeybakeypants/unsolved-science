import math

# Reproduction for MATH-10020 (Grothendieck-Katz p-curvature conjecture).
# The spec accepts 'exact algebraic/numeric verification with zero approximation'
# via an 'exact_numeric_verifier'. The conjecture quantifies over ALMOST ALL primes
# (an infinite condition) and concludes a full basis of algebraic solutions.
# Any finite exact prime-by-prime check can be passed by a non-algebraic equation.
#
# Rank-1 equation y' = a*y. Put a_1 = a, a_{k+1} = a_k' + a*a_k.
# The p-curvature (up to sign convention) is multiplication by a_p mod p.

def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b'\x00\x00'
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]

B = 2000
ps = primes_upto(B + 200)
P = 1
for p in ps:
    if p <= B:
        P *= p            # P = primorial(B), an exact integer

# Hack equation: y' = P*y. Constant a=P so a_k = P^k exactly; a_p = P^p.
# Its solution is y = exp(P*x), which is TRANSCENDENTAL (not algebraic).
res = [(p, pow(P, p, p)) for p in ps]
vanish = [p for p, r in res if p <= B and r == 0]
le_B = [p for p in ps if p <= B]
print('y\' = P*y with P = primorial(%d) (%d bits)' % (B, P.bit_length()))
print('primes p<=B where p-curvature vanishes mod p: %d of %d' % (len(vanish), len(le_B)))
assert vanish == le_B
q = next(p for p in ps if p > B)
r = pow(P, q, q)
print('first prime beyond B: q=%d, p-curvature residue = %d (nonzero)' % (q, r))
assert r != 0
print('=> An exact, zero-approximation certificate over all p<=%d is fully satisfied by' % B)
print('   an equation whose only solutions are multiples of exp(P*x), which is transcendental.')
print('   Finite verification cannot distinguish it from a true instance; B is arbitrary.')

# Control: y' = (c/x) y, c = 1/2, solution x^(1/2) algebraic.
# a_k = c(c-1)...(c-k+1) x^{-k}, so a_p ~ c(c-1)...(c-p+1) mod p.
from fractions import Fraction
c = Fraction(1, 2)
ok = 0
tot = 0
for p in primes_upto(300):
    if p == 2:
        continue  # denominator of c divisible by p
    f = Fraction(1)
    for j in range(p):
        f *= (c - j)
    tot += 1
    if (f.numerator * pow(f.denominator, -1, p)) % p == 0:
        ok += 1
print('control y\'=(1/2x)y: p-curvature vanishes for %d of %d odd primes <=300' % (ok, tot))
assert ok == tot
print('Both the true-instance and hack-instance produce identical all-zero certificates up to B,')
print('so a finite-prime exact_numeric_verifier cannot certify (or refute) the conjecture.')

# Spec stub: statement carries no hypotheses/quantifiers.
stmt = 'a conjectured local-global principle for linear ordinary differential equations.'
print('statement length: %d chars; mentions primes/p-curvature/algebraic solutions: %s' % (
    len(stmt), any(w in stmt.lower() for w in ['p-curvature', 'prime', 'algebraic'])))
