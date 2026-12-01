import json
from fractions import Fraction

SPEC = {
    "id": "FORM-21461",
    "title": "Revisiting the Six Human-Centered Artificial Intelligence Grand Challenges in the Age of Generative AI",
    "domain": "Formal Sciences",
    "subfield": "Artificial Intelligence & Machine Learning",
    "publication_year": 2026,
    "cited_by_count": 17,
    "statement": "Peer-reviewed open frontier (2026, 17 citations) in Computer Science \u203a Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21461",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    },
}


def tokens(text):
    cleaned = ''.join(c if c.isalnum() else ' ' for c in text.lower())
    return cleaned.split()


# 1. The only numbers in the statement are catalog metadata, not a target quantity.
toks = tokens(SPEC["statement"])
nums = [t for t in toks if t.isdigit()]
print("numeric tokens in statement:", nums)
assert nums == [str(SPEC["publication_year"]), str(SPEC["cited_by_count"])]

# 2. No mathematical object, claim, or target appears in the statement.
math_words = ["theorem", "prove", "proof", "conjecture", "lemma", "bound", "equals",
              "integer", "matrix", "sequence", "polynomial", "inequality", "constant", "value"]
hits = [w for w in math_words if w in toks]
print("mathematical terms in statement:", hits)
assert hits == []

# 3. The criteria string names no target, input schema, tolerance reference, or formal statement.
crit = tokens(SPEC["verification"]["criteria"])
print("criteria tokens:", len(crit))
assert "target" not in crit and "statement" not in crit and "theorem" not in crit


# 4. A verifier that faithfully implements the criteria
#    ("exact ... verification with zero approximation") can only test the
#    payload's internal exactness. The spec supplies no reference to compare against.
def lucas_lehmer(p):
    m = (1 << p) - 1
    s = 4
    for _ in range(p - 2):
        s = (s * s - 2) % m
    return s == 0


def exact_numeric_verifier(spec, payload):
    kind = payload["kind"]
    if kind == "rational_identity":
        return Fraction(payload["lhs"]) == Fraction(payload["rhs"])
    if kind == "mersenne_prime":
        return lucas_lehmer(payload["p"])
    return False


payloads = [
    {"kind": "rational_identity", "lhs": "1/3", "rhs": "2/6"},
    {"kind": "rational_identity", "lhs": "7/21", "rhs": "1/3"},
    {"kind": "mersenne_prime", "p": 61},
]
bad = {"kind": "rational_identity", "lhs": "1/3", "rhs": "1/4"}

# Swap the spec for completely unrelated content; the verdicts must not change.
other_specs = [
    SPEC,
    dict(SPEC, title="Riemann Hypothesis", subfield="Number Theory"),
    dict(SPEC, title="Navier-Stokes regularity", subfield="Fluid Dynamics"),
    {},
]

verdicts = []
for sp in other_specs:
    row = tuple(exact_numeric_verifier(sp, p) for p in payloads)
    verdicts.append(row)
    print("spec title =", sp.get("title", "<empty>")[:40], "-> verdicts", row)

assert all(v == (True, True, True) for v in verdicts)
assert exact_numeric_verifier(SPEC, bad) is False
print("false identity rejected: only internal consistency is checked")

# 5. Domain/tier mismatch evidence: the source DOI prefix is a Taylor & Francis
#    human-computer-interaction journal prefix, and the title is a position/
#    grand-challenge discussion, not a formal object.
doi = "10.1080/10447318.2026.2641703"
print("source DOI:", doi, "| tier:", SPEC["verification"]["tier"], "| verifier_repo:", SPEC["verification"]["verifier_repo"])
assert SPEC["verification"]["tier"] == "tier1_formal" and "pending" in SPEC["verification"]["verifier_repo"]

print(json.dumps({
    "unrelated_trivial_payloads_accepted": sum(verdicts[0]),
    "spec_variants_with_identical_verdicts": len(set(verdicts)) == 1,
    "target_quantities_in_spec": 0,
}))
print("PROOF: tier1_formal/exact_numeric_verifier has no target, so any exact trivia passes irrespective of FORM-21461 content.")
