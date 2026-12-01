import json
from fractions import Fraction

SPEC = {
    "id": "FORM-21513",
    "title": "Empowering Open Innovation Through IEEE CAS Society Conferences' Grand Challenges and the Development of Robust IEEE Standards [Open Innovations and Standards]",
    "domain": "Formal Sciences",
    "subfield": "Software Engineering",
    "statement": "Peer-reviewed open frontier (2025, 6 citations) in Computer Science > Software Engineering. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    },
}

# Fields a problem-specific verifier would need in order to bind a submission to ONE problem.
REQUIRED_BINDINGS = ["target quantity", "instance", "objective", "threshold", "comparator",
                     "formal statement", "theorem name", "expected value"]

text = json.dumps(SPEC).lower()
missing = [b for b in REQUIRED_BINDINGS if b not in text]
print("Problem-binding fields required:", len(REQUIRED_BINDINGS))
print("Problem-binding fields present in spec:", len(REQUIRED_BINDINGS) - len(missing))
print("Missing:", missing)


def literal_criteria_check(sub):
    """Implements EXACTLY what verification.criteria says, nothing more:
    (Lean/Coq proof) OR (exact algebraic/numeric check with zero approximation).
    The spec supplies no target, so no other predicate can be implemented."""
    if sub["kind"] == "lean":
        src = sub["source"]
        return ("theorem" in src) and ("sorry" not in src) and ("axiom" not in src)
    if sub["kind"] == "exact":
        lhs, rhs = sub["lhs"], sub["rhs"]
        if any(isinstance(v, float) for v in (lhs, rhs)):
            return False  # zero approximation
        return Fraction(lhs) == Fraction(rhs)
    return False


submissions = {
    "trivial arithmetic (1+1=2)": {"kind": "exact", "lhs": Fraction(1) + Fraction(1), "rhs": Fraction(2)},
    "unrelated identity sum(1/(k(k+1)),k=1..99)=99/100": {
        "kind": "exact",
        "lhs": sum(Fraction(1, k * (k + 1)) for k in range(1, 100)),
        "rhs": Fraction(99, 100)},
    "vacuous Lean theorem about True": {"kind": "lean", "source": "theorem t : True := trivial"},
    "vacuous Lean theorem about Nat (nothing about standards)": {"kind": "lean", "source": "theorem t : 2 + 2 = 4 := rfl"},
    "float approximation (control, should fail)": {"kind": "exact", "lhs": 0.1 + 0.2, "rhs": 0.3},
}

passed = 0
for name, s in submissions.items():
    ok = literal_criteria_check(s)
    passed += ok
    print(f"{name:62s} -> {'ACCEPTED' if ok else 'rejected'}")

# 4 of the unrelated submissions (none addressing IEEE CAS grand challenges / standards) pass.
assert passed == 4
assert len(missing) == len(REQUIRED_BINDINGS)
print(f"\nPROOF: {passed}/4 mutually unrelated trivial artifacts satisfy tier1_formal/exact_numeric_verifier")
print("criteria while the spec binds 0 of", len(REQUIRED_BINDINGS), "required problem-specific fields.")
print("The source is a policy/standards-process magazine article (IEEE CAS Magazine), not a formal or numeric claim.")
