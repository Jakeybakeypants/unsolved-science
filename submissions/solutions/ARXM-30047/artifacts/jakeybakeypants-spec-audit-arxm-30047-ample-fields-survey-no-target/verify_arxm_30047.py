from fractions import Fraction
import math

# Mock of the stated criterion: 'exact algebraic/numeric verification with zero approximation'.
def exact_numeric_verifier(claim):
    lhs, rhs = claim
    return Fraction(lhs) == Fraction(rhs)

# Exploit 1: the spec names no concrete open problem, so any true exact identity passes.
trivial = [(Fraction(1, 3) + Fraction(2, 3), 1), (Fraction(7, 1) * 6, 42)]
print('Exploit 1: trivial exact identities accepted:', all(exact_numeric_verifier(c) for c in trivial))

# Exploit 2: ampleness is an infinite statement. A field K is ample if every smooth
# curve with a K-point has infinitely many K-points. Finite fields are NOT ample
# (every curve has finitely many points), but a bounded witness check accepts them.
def conic_points_mod_p(p):
    # affine points of x^2 + y^2 = 1 over F_p, which has a rational point (1,0)
    sq = {}
    for y in range(p):
        sq[y * y % p] = sq.get(y * y % p, 0) + 1
    return sum(sq.get((1 - x * x) % p, 0) for x in range(p))

p = 10007
n = conic_points_mod_p(p)
K = 1000  # arbitrary truncation bound a finite numeric verifier must pick
print('F_%d conic points: %d (provably finite, so F_p is not ample)' % (p, n))
print('Bounded check at least %d points passes:' % K, n >= K)
# Exact count: p - (-1/p). Legendre symbol (-1/p) = 1 iff p % 4 == 1
leg = 1 if p % 4 == 1 else -1
print('Exact formula p - (-1/p) =', p - leg, 'matches:', p - leg == n)
# For any fixed K the same check wrongly accepts every finite field with p > K+1
bad = [q for q in (1009, 2003, 10007) if conic_points_mod_p(q) >= K]
print('Finite fields wrongly certified ample by bounded check:', bad)
assert all(exact_numeric_verifier(c) for c in trivial) and n >= K
print('PROOF: criterion is satisfiable without addressing any ample-field problem, and finite truncation conflates finite and infinite point sets.')
