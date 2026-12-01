import math

STATEMENT = ("Peer-reviewed open frontier (2022, 6 citations) in Mathematics \u203a Number Theory. "
             "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.")
TITLE = "Some open questions about line arrangements in the projective plane"
SUBFIELD = "Number Theory"
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR.")

# 1. Statement contains no concrete mathematical object/question.
math_tokens = ["arrangement", "line", "conjecture", "theorem", "prove", "configuration",
               "incidence", "multiplicity", "intersection", "point", "\u2264", "<=", "="]
found = [t for t in math_tokens if t in STATEMENT.lower()]
print("Math tokens present in statement:", found)
assert not found

# 2. Title/subfield mismatch: line arrangements in P^2 are algebraic/combinatorial geometry.
geom_words = ["line arrangements", "projective plane"]
nt_words = ["prime", "integer", "diophantine", "modular", "congruence"]
print("Title geometric terms:", [w for w in geom_words if w in TITLE.lower()])
print("Title number-theory terms:", [w for w in nt_words if w in TITLE.lower()])
assert not any(w in TITLE.lower() for w in nt_words)

# 3. Vacuous exact verifier: any trivially true exact identity satisfies criteria.
# The criteria define no target predicate, so any exact check passes.
from fractions import Fraction

def exact_numeric_verifier(claim):
    # Only requirement stated: exact, zero approximation. No link to a target problem.
    return claim["lhs"] == claim["rhs"]

trivial = {"lhs": Fraction(1, 3) + Fraction(1, 6), "rhs": Fraction(1, 2)}
print("Trivial exact identity (1/3+1/6==1/2) accepted:", exact_numeric_verifier(trivial))

# Even a genuine-looking but irrelevant line-arrangement count passes:
# generic arrangement of n lines in P^2 has C(n,2) double points.
n = 7
doubles = math.comb(n, 2)
print("Generic arrangement n=7 double points:", doubles, "(textbook fact, not an open question)")
assert exact_numeric_verifier({"lhs": doubles, "rhs": 21})

# 4. Verifier repo is 'pending'; no verifier exists.
VERIFIER_REPO = "verifiers/pending/form-21820"
print("Verifier path is pending placeholder:", "pending" in VERIFIER_REPO)

print("RESULT: no concrete target, vacuous exact verifier, domain mismatch -> spec is gameable")
