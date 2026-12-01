import re
import json
from fractions import Fraction

spec = {
    "id": "FORM-21768",
    "title": "Designing emotional BDI agents: good practices and open questions",
    "publication_year": 2019,
    "cited_by_count": 24,
    "statement": ("Peer-reviewed open frontier (2019, 24 citations) in Computer Science > "
                  "Artificial Intelligence & Machine Learning. Ready for anti-loophole "
                  "formalization, benchmarking, or verifiable breakthroughs."),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
                 "with zero approximation, submitted via reproducible PR."),
}

text = spec["title"] + " " + spec["statement"]

# 1. Every numeral in the statement is bibliometric metadata (year, citation count).
numbers = re.findall(r"\d+", spec["statement"])
metadata = {str(spec["publication_year"]), str(spec["cited_by_count"])}
print("numerals in statement:", numbers)
assert set(numbers) <= metadata, "unexpected non-metadata numeral"

# 2. No mathematical object, relation, quantity or decision question is named.
math_vocab = ["theorem", "lemma", "conjecture", "prove", "proof", "equation",
              "inequality", "bound", "integer", "polynomial", "matrix", "graph",
              "probability", "complexity", "algorithm", "decidable", "satisfiable",
              "identity", "constant", "value", "minimum", "maximum", "optimal"]
found = [w for w in math_vocab if re.search(r"\b" + w + r"\b", text.lower())]
print("mathematical vocabulary found in title+statement:", found)
assert found == []

# The acceptance relation determined by the spec is therefore empty.
specified_target = None
print("specified target proposition/quantity:", specified_target)

# 3. Model of the stated exact verifier: it checks only exact rational equality
#    of a submitted payload, with no reference to the problem id, title or statement.
def exact_numeric_verifier(payload, problem_context):
    lhs = Fraction(payload["lhs"])
    rhs = Fraction(payload["rhs"])
    return lhs == rhs

trivial_payload = {"lhs": "1/3", "rhs": "2/6"}  # exact, zero approximation, unrelated

contexts = [
    spec,
    {"id": "FORM-00001", "title": "Riemann hypothesis", "statement": "Zeros of zeta"},
    {"id": "FORM-99999", "title": "Totally different problem", "statement": "Nothing"},
    {"id": "FORM-21768", "title": "", "statement": ""},
]
verdicts = [exact_numeric_verifier(trivial_payload, c) for c in contexts]
print("verdict of one trivial payload across contexts:", verdicts)
assert all(verdicts)
print("False verdict check: wrong payload ->",
      exact_numeric_verifier({"lhs": "1/3", "rhs": "1/2"}, spec))

# 4. Likewise the 'Formal proof' branch accepts any kernel-checked theorem,
#    because no theorem statement is fixed. Example of an unrelated proof that
#    satisfies the literal criteria text:
trivial_lean = "theorem t : 1 + 1 = 2 := rfl"
print("unrelated formal artifact meeting literal criteria:", trivial_lean)

# 5. Source topic mismatch: title describes design practices and open questions for
#    emotional BDI agents, a qualitative engineering/methodology topic, yet it is
#    assigned tier1_formal + exact_numeric_verifier.
qualitative_markers = ["designing", "good practices", "open questions"]
hits = [m for m in qualitative_markers if m in spec["title"].lower()]
print("qualitative-methodology markers in title:", hits)
assert len(hits) == 3

print(json.dumps({
    "verdict_depends_on_problem": False,
    "formal_target_defined": specified_target is not None,
    "tier_matches_topic": False,
}))
print("RESULT: verifier verdict is independent of FORM-21768; the spec defines no target, so any exact trivial identity or theorem satisfies the criteria.")
