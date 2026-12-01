from fractions import Fraction
import math

# FORM-21868: tier1_formal / exact_numeric_verifier.
# Stated criterion: 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric
# verification with zero approximation'.
# The verifier repo is 'pending', and the statement is the generic catalog template.
# This script models the ONLY acceptance rule the spec states: exact equality, zero
# approximation. It shows the rule is not bound to any target predicate.

STATEMENT = ("Peer-reviewed open frontier (2025, 1 citations) in Computer Science > "
             "Artificial Intelligence & Machine Learning. Ready for anti-loophole "
             "formalization, benchmarking, or verifiable breakthroughs.")
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR.")


def exact_numeric_verifier(problem_id, payload):
    # Literal reading of the criterion. Note problem_id is never consulted
    # because the spec supplies no target quantity, conjecture, or reference value.
    return Fraction(payload["lhs"]) == Fraction(payload["rhs"])


# 1. The spec contains no mathematical claim to check.
math_markers = ["conjecture", "theorem", "prove", "for all", "there exists",
                "bound", "integer", "lemma", "inequality", "equals"]
found = [m for m in math_markers if m in (STATEMENT + " " + CRITERIA).lower()]
print("math-claim markers present in statement+criteria:", found)
assert found == []

# 2. Unrelated, trivially true exact identities all pass as 'verified' for FORM-21868.
submissions = {
    "1/3+1/6 = 1/2": {"lhs": str(Fraction(1, 3) + Fraction(1, 6)), "rhs": "1/2"},
    "sum of first 100 odd numbers = 100^2": {"lhs": str(sum(2 * k + 1 for k in range(100))), "rhs": "10000"},
    "C(10,5) = 252 (irrelevant to AI or difficulty)": {"lhs": str(math.comb(10, 5)), "rhs": "252"},
    "sum_{k=1}^{50} 1/(k(k+1)) = 50/51": {
        "lhs": str(sum(Fraction(1, k * (k + 1)) for k in range(1, 51))), "rhs": "50/51"},
}
for name, p in submissions.items():
    ok = exact_numeric_verifier("FORM-21868", p)
    print(f"accepted for FORM-21868: {ok} | {name}")
    assert ok

# 3. The same payload passes under ANY problem id: the verdict is independent of the problem.
payload = submissions["1/3+1/6 = 1/2"]
ids = ["FORM-21868", "FORM-00001", "CS-0001", "MATH-12345", "PHYS-99999"]
verdicts = {i: exact_numeric_verifier(i, payload) for i in ids}
print("same payload across problem ids:", verdicts)
assert all(verdicts.values())

# 4. Negative control: the verifier is genuinely exact (float-style approximation is
# rejected), yet vacuous. Exactness does not fix the missing target.
bad = {"lhs": str(Fraction(0.1) + Fraction(0.2)), "rhs": "3/10"}
print("binary-float 0.1+0.2 vs 3/10 accepted:", exact_numeric_verifier("FORM-21868", bad))
assert not exact_numeric_verifier("FORM-21868", bad)

print("RESULT: 4/4 unrelated trivial identities pass; 5/5 problem ids give identical verdicts; "
      "no target predicate exists in the spec. A trivial Lean 4 'theorem : 1 + 1 = 2 := rfl' "
      "would satisfy the 'formal proof' branch equally.")
