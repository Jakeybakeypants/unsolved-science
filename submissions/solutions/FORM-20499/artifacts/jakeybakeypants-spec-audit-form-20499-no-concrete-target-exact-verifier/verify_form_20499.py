import math
from fractions import Fraction

STATEMENT = ("Peer-reviewed open frontier (2013, 4 citations) in Mathematics > Analysis & PDEs. "
             "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.")
TITLE = "Five open problems in compressible mathematical fluid dynamics"
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, "
            "submitted via reproducible PR.")

# 1. Statement/criteria contain no concrete mathematical target.
math_markers = ['equation', 'theorem', 'prove', 'conjecture', 'bound', 'exists', 'for all',
                'navier', 'stokes', 'euler', 'blow', 'regularity', 'density', 'viscosity']
hits = [m for m in math_markers if m in (STATEMENT + ' ' + CRITERIA).lower()]
print('Title announces', 5, 'problems; statement names', 0, 'of them')
print('Mathematical markers found in statement+criteria:', hits)

# 2. Exact-numeric verifier is vacuous: any exact identity passes the stated criterion.
def exact_numeric_verifier(payload):
    # Only checks 'zero approximation': exact rational arithmetic, no link to a target claim.
    a, b = payload['lhs'], payload['rhs']
    return a == b

# Irrelevant true identities pass, e.g. unrelated to compressible fluid dynamics.
trivial = {'lhs': Fraction(1, 3) + Fraction(1, 6), 'rhs': Fraction(1, 2)}
print('Irrelevant exact identity 1/3+1/6==1/2 accepted:', exact_numeric_verifier(trivial))
# Even a trivially true statement about a 1D isentropic pressure law p=rho^gamma
g = Fraction(7, 5)
rho = Fraction(2)
lhs = rho * g * rho ** (g.numerator - g.denominator) if False else Fraction(1)
print('Placeholder fluid-flavoured identity accepted:', exact_numeric_verifier({'lhs': lhs, 'rhs': Fraction(1)}))

# 3. Tier mismatch: open PDE regularity/existence questions are not decidable by finite exact numerics.
# A finite exact check on N grid cases cannot establish an infinite-dimensional claim.
def finite_check(N):
    # toy: sum_{k<=N} 1/(k(k+1)) = N/(N+1) exactly, never equals 1 for any finite N
    s = sum(Fraction(1, k * (k + 1)) for k in range(1, N + 1))
    return s, s == 1
for N in (10, 100, 1000):
    s, ok = finite_check(N)
    print('N=%d exact partial sum != limit 1 (finite exact data cannot certify limit): %s' % (N, not ok))

assert hits == [] or len(hits) < 3
assert exact_numeric_verifier(trivial)
print('RESULT: criteria accept vacuous exact claims; no identifiable target among the five problems.')
