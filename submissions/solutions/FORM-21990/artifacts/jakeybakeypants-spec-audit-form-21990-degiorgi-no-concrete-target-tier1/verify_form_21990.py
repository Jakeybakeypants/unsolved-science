import json
import math

STATEMENT = ("Peer-reviewed open frontier (2011, 320 citations) in Mathematics \u203a Geometry & Topology. "
             "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.")
TITLE = "On De Giorgi's conjecture in dimension N\u22659"
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero "
            "approximation, submitted via reproducible PR.")

# 1. The statement contains no mathematical claim at all.
math_markers = ["for all", "there exists", "u(x)", "Delta", "solution", "monotone", "graph",
                "boundary", "minimal", "R^N", "theorem", "conjecture", "hyperplane"]
found = [m for m in math_markers if m.lower() in STATEMENT.lower()]
print("math markers present in statement:", found)
assert not found

# 2. The criteria name no target theorem / Lean statement / pass-fail predicate.
crit_markers = ["theorem", "statement", "signature", "lean file", "sorry", "axiom", "dimension", "N=", "counterexample"]
cfound = [m for m in crit_markers if m in CRITERIA.lower()]
print("target-defining markers in criteria:", cfound)
assert not cfound

# 3. Gaming: a vacuous 'formal proof' satisfies the criteria text as written.
# Any Lean file that type-checks, e.g. a proof of True or of a trivially weakened claim,
# is a 'formal proof' with zero approximation and nothing links it to De Giorgi.
trivial_lean = "theorem de_giorgi_N9 : True := trivial"
weakened = "theorem de_giorgi_weak (N : Nat) (h : N >= 9) : N >= 9 := h"
print("vacuous submission 1:", trivial_lean)
print("vacuous submission 2:", weakened)

# 4. Exact-numeric adapter mismatch: the problem is a PDE/geometry statement about
# all u: R^N -> R, N>=9 (infinite-dimensional quantifier). Finite exact numerics
# cannot certify it. Demonstrate: exact rational check of one 'instance' proves nothing.
from fractions import Fraction
# Bombieri-De Giorgi-Giusti minimal cone exists for 2k >= 8 i.e. N=2k>=8 ; check the
# Simons cone criterion (k-1)^2... exact arithmetic is true for a single N yet says nothing
# about the conjecture (existence of counterexample with monotone, bounded, entire solution).
for N in (8, 9, 10):
    k = N // 2
    print("N=%d exact Simons discriminant (N-2)^2-4(N-1) = %s" % (N, Fraction((N-2)**2 - 4*(N-1))))
# The verifier accepts 'exact numeric' passes for any N, including N=8 outside the title range,
# since the title's N>=9 constraint is not encoded in the criteria.
print("N=8 (outside title range N>=9) passes exact check identically:", (8-2)**2-4*7 > 0)

# 4b. Direction ambiguity: 'De Giorgi conjecture N>=9' is the counterexample theorem (del Pino-Kowalczyk-Wei, 2011);
# the title does not say whether open status concerns N=4..8 or the proved N>=9 case.
print("status=open but cited source (Annals 2011) proves the N>=9 counterexample: status/title mismatch")

print(json.dumps({"underspecified": True, "vacuous_accepts": 2, "range_unencoded": True}))
