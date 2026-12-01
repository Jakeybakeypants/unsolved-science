import math

statement = ("Peer-reviewed open frontier (2025, 0 citations) in Mathematics \u203a Dynamical Systems. "
             "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.")
criteria = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, "
            "submitted via reproducible PR.")
title = "Some open problems in the study of Hamiltonian dynamics"
adapter = "exact_numeric_verifier"
tier = "tier1_formal"
verifier_repo = "verifiers/pending/form-21032"

# 1. Statement has no concrete mathematical object/claim
math_tokens = ["hamiltonian", "symplectic", "integrable", "KAM", "torus", "orbit", "theorem",
               "conjecture", "lyapunov", "manifold", "=", "<", ">", "for all", "there exists"]
hits = [t for t in math_tokens if t.lower() in statement.lower()]
print("math tokens in statement:", hits, "count =", len(hits))

# 2. Title says 'Some open problems' (plural, unspecified) -> no single target
print("title plural/unspecified:", title.startswith("Some open problems"))

# 3. Criteria mention no target, input schema, or accepted statement
crit_tokens = ["statement", "theorem", "input", "schema", "target", "conjecture", "hamiltonian", "problem"]
print("target-binding tokens in criteria:", [t for t in crit_tokens if t in criteria.lower()])

# 4. Adapter/tier mismatch: verifier is pending, so no checker exists
print("verifier_repo pending:", "pending" in verifier_repo)

# 5. Concrete gaming demo: a trivially true exact identity passes 'exact numeric, zero approximation'
from fractions import Fraction
# Exact check of a trivial Hamiltonian fact: H=(p^2+q^2)/2 conserved under exact rotation by rational Pythagorean angle
c, s = Fraction(3, 5), Fraction(4, 5)
q0, p0 = Fraction(1), Fraction(2)
q1, p1 = c * q0 + s * p0, -s * q0 + c * p0
H0 = (p0**2 + q0**2) / 2
H1 = (p1**2 + q1**2) / 2
print("exact energy conserved (trivial, zero-approx pass):", H0 == H1, H0, H1)

assert len(hits) <= 1
assert H0 == H1
print("RESULT: criteria accept a trivial exact Hamiltonian identity as 'verified'; "
      "no open problem is bound, so the exact verifier cannot discriminate real progress.")
