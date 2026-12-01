import json
import math

# Spec for FORM-21581 as given in the catalog.
spec = {
    "title": "SOME UNSOLVED PROBLEMS IN GENERAL SYSTEMS THEORY (II)",
    "subfield": "Artificial Intelligence & Machine Learning",
    "statement": "Peer-reviewed open frontier (1997, 4 citations) in Computer Science \u203a Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
}

# Check 1: statement contains no concrete mathematical object / target.
concrete_markers = ["prove", "show that", "find", "determine", "conjecture", "theorem",
                    "bound", "for all", "there exists", "minimum", "maximum", "="]
stmt = spec["statement"].lower()
found = [m for m in concrete_markers if m in stmt]
print("concrete-target markers in statement:", found)

# Check 2: criteria reference no problem-specific quantity.
crit = spec["criteria"].lower()
problem_specific = [w for w in ["system", "systems theory", "morphism", "category", "state", "input", "output", "realization"] if w in crit]
print("problem-specific terms in criteria:", problem_specific)

# Check 3: a trivially true exact numeric 'verification' satisfies the criteria text.
def exact_numeric_verifier(payload):
    # Literal reading of the criteria: exact, zero approximation. Nothing says WHAT is checked.
    from fractions import Fraction
    lhs = Fraction(payload["a"]) + Fraction(payload["b"])
    return lhs == Fraction(payload["c"])

trivial = {"a": "1/3", "b": "2/3", "c": "1"}
print("trivial exact identity 1/3+2/3==1 passes:", exact_numeric_verifier(trivial))

# Check 4: tier/domain mismatch: 1997 general systems theory paper (Int. J. General Systems)
# is filed under AI & ML, and the source's problems are conceptual, not numeric.
print("title says general systems theory, subfield says:", spec["subfield"])

assert found == []
assert problem_specific == []
assert exact_numeric_verifier(trivial)
print("RESULT: criteria are target-free; any exact identity satisfies them (vacuous verifier).")
