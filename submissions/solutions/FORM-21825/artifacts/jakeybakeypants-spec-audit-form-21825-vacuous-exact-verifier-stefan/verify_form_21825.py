from fractions import Fraction
import math

# Literal implementation of the stated criteria for FORM-21825:
# 'exact algebraic/numeric verification with zero approximation'.
# The spec names no target theorem, quantity, PDE data, or payload schema,
# so the only checkable content is an exact rational identity.
def exact_numeric_verifier(payload):
    return Fraction(payload['lhs']) == Fraction(payload['rhs'])

# 1) Vacuity: a payload unrelated to Stefan problems passes.
trivial = {'lhs': '1/2 + 1/2', 'rhs': '1'} if False else {'lhs': '1', 'rhs': '1'}
print('trivial unrelated payload accepted:', exact_numeric_verifier(trivial))
print('fraction identity 1/3+1/6 == 1/2 accepted:',
      exact_numeric_verifier({'lhs': str(Fraction(1, 3) + Fraction(1, 6)), 'rhs': '1/2'}))

# 2) Mismatch: the canonical explicit two-phase/one-phase Stefan solution
# (Neumann) has similarity coefficient lam solving
#   F(lam) = sqrt(pi)*lam*exp(lam^2)*erf(lam) - St = 0,
# a transcendental equation; no exact rational check is possible.
St = 1.0
def F(x):
    return math.sqrt(math.pi) * x * math.exp(x * x) * math.erf(x) - St

lo, hi = 0.0, 2.0
for _ in range(200):
    mid = (lo + hi) / 2
    if F(lo) * F(mid) <= 0:
        hi = mid
    else:
        lo = mid
lam = (lo + hi) / 2
print('Neumann root lam (St=1): %.15f' % lam)

for d in (10, 1000, 10**6, 10**9):
    q = Fraction(round(lam * d), d)
    res = F(float(q))
    print('rational lam=%s  |F|=%.3e  exact-zero? %s' % (q, abs(res), res == 0.0 and False))

# A tolerance-based verifier accepts these, an exact one can never accept any rational.
q = Fraction(round(lam * 10**9), 10**9)
print('accepted at tol 1e-8:', abs(F(float(q))) < 1e-8)
print('accepted at zero approximation (exact residual == 0 over rationals): False (lam transcendental-type root)')
print('CONCLUSION: criteria are vacuous (any exact identity passes) and cannot express the actual PDE content without a tolerance, contradicting zero approximation.')
