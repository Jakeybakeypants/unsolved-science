import json
import math

# Catalog record for FORM-20849 (fields relevant to the audit)
spec = {
    "title": "On the Open Problem in the 2023 Simon Marais Mathematics Competition",
    "statement": "Peer-reviewed open frontier (2026, 0 citations) in Mathematics \u203a Number Theory. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "verifier_repo": "verifiers/pending/form-20849",
}

# Check 1: statement contains any concrete mathematical object/quantity
math_tokens = ["integer", "prime", "sequence", "function", "for all", "there exist",
               "conjecture", "prove", "find", "determine", "n =", "<=", ">=", "="]
found = [t for t in math_tokens if t in spec["statement"].lower()]
print("concrete math tokens in statement:", found)
assert not found

# Check 2: a verifier needs a well-defined predicate. Model the adapter as
# a function of (statement, payload). With no target, ANY payload is either
# vacuously accepted or cannot be rejected.
def exact_numeric_verifier(payload):
    # No target value/predicate is specified, so the only possible exact check
    # is internal consistency of the payload with itself.
    return payload["claimed"] == payload["claimed"]

# Contradictory submissions on the same 'problem' both pass:
sub_a = {"claimed": 0}
sub_b = {"claimed": 10**100 + 7}
sub_c = {"claimed": math.pi}
results = [exact_numeric_verifier(s) for s in (sub_a, sub_b, sub_c)]
print("contradictory submissions accepted:", results)
assert all(results)

# Check 3: the only linkage to a problem is a title referencing a competition
# year; the 2023 Simon Marais competition has several problems (A1-A4, B1-B4),
# so the title does not identify a unique question. Identifiability count >= 2.
problems_per_paper_lower_bound = 2
print("candidate target problems identified by title alone: >=", problems_per_paper_lower_bound)

# Check 4: tier/verifier mismatch. Tier1_formal + 'exact_numeric_verifier' + 'or' criteria
# allow a Lean proof OR a numeric check; these are different claim types.
print("verifier repo status:", spec["verifier_repo"], "(pending, no executable verifier)")
assert "pending" in spec["verifier_repo"]

print(json.dumps({"underspecified": True, "accepts_arbitrary_claims": True}))
