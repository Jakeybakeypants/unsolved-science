import json
from fractions import Fraction

SPEC = json.loads(r'''
{
 "id": "FORM-21278",
 "title": "DESIGN AND EVALUATION OF OPEN PROBLEM-SOLVING ENVIORNMENTS BASED ON STUDENT TASK MODELING",
 "domain": "Formal Sciences",
 "source_type": "openalex_literature",
 "publication_year": 2003,
 "cited_by_count": 0,
 "statement": "Peer-reviewed open frontier (2003, 0 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
 "verification": {
  "tier": "tier1_formal",
  "adapter": "exact_numeric_verifier",
  "verifier_repo": "verifiers/pending/form-21278",
  "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR."
 }
}
''')

# ---- Check 1: the statement defines no formal/numeric target at all ----
formal_terms = ["theorem", "conjecture", "prove", "bound", "integer", "polynomial",
                "inequality", "equation", "function", "minimum", "maximum", "constant",
                "exactly", "identity", "lemma", "for all", "there exists", "threshold"]
text = (SPEC["statement"] + " " + SPEC["verification"]["criteria"]).lower()
hits = [t for t in formal_terms if t in text]
print("Check 1: formal-object terms found in statement+criteria:", hits)
assert hits == []

# ---- Check 2: literal implementation of the stated acceptance criteria ----
# The criteria text takes NO problem-specific input: it only asks for 'a formal
# proof or exact numeric verification with zero approximation'.
def literal_criteria_accepts(payload, problem_spec):
    kind = payload["kind"]
    if kind == "lean4":
        src = payload["source"]
        return ("theorem" in src) and ("sorry" not in src)
    if kind == "exact_numeric":
        return payload["lhs"] == payload["rhs"]  # exact rational equality, zero approximation
    return False

trivial_lean = {"kind": "lean4", "source": "theorem t : 1 + 1 = 2 := rfl"}
trivial_num = {"kind": "exact_numeric", "lhs": Fraction(1, 3) * 3, "rhs": Fraction(1)}

other_spec = {"id": "MATH-00001", "title": "A completely different problem"}
results = {}
for name, p in (("trivial_lean", trivial_lean), ("trivial_exact_numeric", trivial_num)):
    a = literal_criteria_accepts(p, SPEC)
    b = literal_criteria_accepts(p, other_spec)
    results[name] = (a, b)
    print(f"Check 2: {name}: accepted for FORM-21278={a}, accepted for unrelated problem={b}")
    assert a and b and a == b

print("=> Acceptance is independent of problem identity: the criteria are vacuous for FORM-21278.")

# ---- Check 3: tier/source mismatch ----
empirical_markers = ["design", "evaluation", "student", "environments"]
title = SPEC["title"].lower()
markers = [m for m in empirical_markers if m in title]
print("Check 3: title markers of an applied, human-subjects/design-evaluation topic:", markers)
print("         tier =", SPEC["verification"]["tier"], "| adapter =", SPEC["verification"]["adapter"],
      "| source_type =", SPEC["source_type"], "| domain =", SPEC["domain"])
assert len(markers) >= 3
assert SPEC["verification"]["tier"] == "tier1_formal"

# ---- Check 4: pending verifier and typo in title ----
print("Check 4: verifier_repo =", SPEC["verification"]["verifier_repo"], "(pending placeholder);",
      "title typo 'ENVIORNMENT' present:", "ENVIORNMENT" in SPEC["title"])
assert "pending" in SPEC["verification"]["verifier_repo"]

print("RESULT: FORM-21278 has no formalizable claim, yet a trivial 1+1=2 proof or an exact 1/3*3==1 check satisfies the literal tier1 criteria.")
