import json

# Problem spec fields for FORM-21791 (copied from the catalog entry)
spec = {
    "title": "Five big open questions in computing education",
    "subfield": "Software Engineering",
    "statement": "Peer-reviewed open frontier (2018, 13 citations) in Computer Science > Software Engineering. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
}

# 1. Does the statement contain any formal/mathematical object a verifier could check?
formal_markers = ["prove", "theorem", "conjecture", "lemma", "integer", "bound",
                  "graph", "matrix", "polynomial", "minimum", "maximum", "equals",
                  "for all", "there exists", "=", "<", ">"]
stmt = spec["statement"].lower()
hits = [m for m in formal_markers if m in stmt]
# '>' appears only in the breadcrumb 'Computer Science > Software Engineering'
real_hits = [m for m in hits if m != ">"]
print("formal markers in statement (excluding breadcrumb '>'):", real_hits)

# 2. Title is a survey of educational research questions (qualitative, empirical)
title_words = spec["title"].lower().split()
qual = [w for w in title_words if w in ("questions", "open", "big", "education")]
print("qualitative-survey title words:", qual)

# 3. Tier/adapter mismatch: exact verifier demands zero-approximation formal claims,
#    but education research questions are empirical/pedagogical.
exact_required = "zero approximation" in spec["criteria"]
print("criteria demand zero-approximation formal proof:", exact_required)

# 4. Show that a trivially true exact payload satisfies the criteria text since
#    no target quantity, input schema, or expected value is defined.
def toy_exact_verifier(payload):
    # The only thing the criteria define: exact arithmetic with zero approximation.
    # With no target defined, any self-consistent identity passes.
    from fractions import Fraction
    return Fraction(payload["lhs"]) == Fraction(payload["rhs"])

trivial = {"lhs": "1/3 + 1/6", "rhs": "1/2"}
# Evaluate the fractions safely without eval
def parse_sum(s):
    from fractions import Fraction
    return sum(Fraction(p.strip()) for p in s.split("+"))
lhs = parse_sum(trivial["lhs"])
rhs = parse_sum(trivial["rhs"])
print("trivial identity accepted by exact check:", lhs == rhs, lhs, rhs)

# 5. Count of identifiable verifier inputs defined by spec
identifiable = [k for k in ("target_quantity", "input_schema", "expected_value", "theorem_statement") if k in spec]
print("defined verifier targets:", len(identifiable))

assert not real_hits
assert exact_required
assert lhs == rhs and len(identifiable) == 0
print("RESULT: tier1_formal/exact_numeric_verifier attached to a qualitative education-research survey with no formal target; any trivial exact identity satisfies the criteria text.")
