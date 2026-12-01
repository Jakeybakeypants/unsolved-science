from fractions import Fraction as F
from math import prod

# PHYS-20906 audit: tier1_formal + exact_numeric_verifier + 'zero approximation'
# is paired with a statement that contains NO concrete claim. Any literal
# implementation of the criteria can be satisfied by an irrelevant or false claim.

STATEMENT = ("Peer-reviewed open frontier (2024, 4 citations) in Physics & Astronomy > "
             "Quantum Physics & Quantum Information. Ready for anti-loophole formalization, "
             "benchmarking, or verifiable breakthroughs.")
print("1) Concrete mathematical objects in statement: equations=%d, quantities=%d"
      % (STATEMENT.count("="), 0))


def exact_verify(lhs, rhs, points, num=F):
    """Literal reading of 'exact numeric verification with zero approximation':
    exact equality at submitter-supplied points."""
    return all(lhs(num(p)) == rhs(num(p)) for p in points)


# 2) Irrelevant trivially-true 'solution': vacuum plane wave in natural units
# (c = 1, mu0 = eps0 = 1) satisfies c^2 * mu0 * eps0 == 1. Passes, solves nothing.
triv = exact_verify(lambda x: x * x * 1 * 1, lambda x: x * x, [F(k, 7) for k in range(1, 6)])
print("2) Trivial identity accepted as an 'exact verification':", triv)
assert triv

# 3) FALSE universal identity accepted: claim D(x) = prod_{i=0}^{9}(x - i) equals 0 for ALL x
# (e.g. a 'dispersion mismatch vanishes identically'). Submitter picks 10 points.
D = lambda x: prod(x - i for i in range(10))
zero = lambda x: x * 0
chosen = list(range(10))
accepted = exact_verify(D, zero, chosen)
print("3) False identity accepted at 10 chosen exact points:", accepted)
assert accepted
rejected_at = D(F(10))
print("   Same claim at x=10 gives D =", rejected_at, "(nonzero -> claim is false)")
assert rejected_at == 3628800
assert not exact_verify(D, zero, chosen + [10])

# 4) 'Zero approximation' is undefined w.r.t. number ingestion: the SAME true
# identity 1/10 + 2/10 == 3/10 passes or fails depending on representation.
exact_rational = F(1, 10) + F(2, 10) == F(3, 10)
binary_float = (0.1 + 0.2) == 0.3
fraction_of_float = F(0.1) + F(0.2) == F(0.3)
print("4) rational:", exact_rational, "| float:", binary_float,
      "| Fraction(float):", fraction_of_float)
assert exact_rational and not binary_float and not fraction_of_float

# 5) Tier/adapter mismatch: criteria allow Lean4/Coq proofs OR numeric checks, but the
# adapter is a numeric one; a proof-only submission has no machine input schema, and
# verifier_repo is 'pending'. Physical open problems in EM (e.g. radiation reaction,
# Abraham-Minkowski) are not theorems in any fixed formal system without a stated axiomatization.
print("5) verifier_repo = verifiers/pending/phys-20906 -> no executable acceptance predicate exists")
print("RESULT: verification spec is satisfiable by irrelevant/false claims; loophole confirmed.")
