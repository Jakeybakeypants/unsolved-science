import json
from fractions import Fraction

spec = {
    "id": "FORM-21922",
    "title": "Intellectual Property Rights, open science and open questions on research data: a biodiversity science perspective",
    "domain": "Formal Sciences",
    "subfield": "Databases & Information Retrieval",
    "statement": "Peer-reviewed open frontier (2026, 0 citations) in Computer Science > Databases & Information Retrieval. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21922",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    },
}

print("=== Check 1: does the spec contain any formal/mathematical target? ===")
text = (spec["title"] + " " + spec["statement"]).lower()
formal_terms = ["theorem", "lemma", "conjecture", "bound", "integer", "polynomial",
                "graph", "matrix", "prove", "equation", "constant", "complexity", "algorithm"]
policy_terms = ["intellectual property", "rights", "open science", "research data", "biodiversity", "perspective"]
f_hits = [t for t in formal_terms if t in text]
p_hits = [t for t in policy_terms if t in text]
print("formal/mathematical terms found:", f_hits, "count =", len(f_hits))
print("legal/policy/biodiversity terms found:", p_hits, "count =", len(p_hits))
assert len(f_hits) == 0 and len(p_hits) >= 4

print("\n=== Check 2: spec has no field that fixes a target statement ===")
statement_fields = [k for k in list(spec) + list(spec["verification"])
                    if k in ("formal_statement", "target", "theorem", "instance", "expected_value", "schema")]
print("fields binding a submission to a target:", statement_fields)
assert statement_fields == []
print("verifier_repo =", spec["verification"]["verifier_repo"], "(pending: no concrete verifier exists)")

print("\n=== Check 3: stand-in verifier implementing ONLY the published criteria ===")
# The verifier is pending, so this is the strictest reading of the text: exact
# rational equality with zero approximation. The problem id is never consulted,
# because nothing in the spec could make it relevant.
def exact_numeric_verifier(payload, problem_id):
    return Fraction(payload["lhs"]) == Fraction(payload["rhs"])

def proof_criterion(lean_src, problem_id):
    # criterion: a Lean 4 file with a theorem and no sorry/admit/axiom
    s = lean_src
    return ("theorem" in s) and not any(w in s for w in ("sorry", "admit", "axiom"))

trivial_payload = {"lhs": "1/3 + 1/6", "rhs": "1/2"}
# Fraction can't parse sums, so use evaluated rational strings
trivial_payload = {"lhs": str(Fraction(1, 3) + Fraction(1, 6)), "rhs": "1/2"}
trivial_lean = "theorem biodiversity_ipr_open_questions : 1 + 1 = 2 := rfl"

for pid in ("FORM-21922", "MATH-00001", "BIO-99999"):
    a = exact_numeric_verifier(trivial_payload, pid)
    b = proof_criterion(trivial_lean, pid)
    print(pid, "numeric accepted:", a, "| lean accepted:", b)
    assert a and b

print("\nIdentical trivial payload and proof pass for FORM-21922 and unrelated problems.")
print("Conclusion: the criteria are problem-independent. A tautology 'solves' a policy/biodiversity")
print("data-governance perspective paper under tier1_formal / exact_numeric_verifier.")
print(json.dumps({"loophole_demonstrated": True, "formal_hits": len(f_hits), "binding_fields": len(statement_fields)}))
