import re

STATEMENT = ("This paper reflects on twenty years of building NLP resources and research "
    "infrastructure for Arabic, a language spoken by hundreds of millions yet historically "
    "underserved relative to languages such as English or Chinese. The first decade focused "
    "on foundational linguistic infrastructure; the second shifted toward computational social "
    "science, social media...")
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero "
    "approximation, submitted via reproducible PR.")
SPEC = {"tier": "tier1_formal", "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/arxc-30180", "subfield": "Software Engineering",
        "title": "Building Arabic NLP from the Ground Up: Twenty Years of Lessons, Failures, and Open Problems"}

# 1. Truncation
print("statement length:", len(STATEMENT), "chars; ends with ellipsis:", STATEMENT.endswith("..."))
last = STATEMENT.rstrip(".").split(";")[-1].strip()
print("final clause is cut off mid-list:", repr(last))

# 2. No formal/quantitative target in the statement
formal_terms = ["theorem", "prove", "conjecture", "bound", "minimum", "maximum", "equation",
                "integer", "constant", "lemma", "algorithm", "complexity", "accuracy", "f1",
                "benchmark", "dataset", "score", "threshold"]
found = [t for t in formal_terms if re.search(r"\b" + re.escape(t) + r"\b", STATEMENT.lower())]
print("formal/measurable target terms found in statement:", found)
print("digit characters in statement:", sum(c.isdigit() for c in STATEMENT))

# 3. Verifier criteria define no target object, reference value or checked relation
crit_l = CRITERIA.lower()
has_ref = any(k in crit_l for k in ["reference", "target", "expected", "statement to prove", "theorem", "schema"])
print("criteria name a reference value / target statement / payload schema:", has_ref)

# 4. Consequence: a verifier of 'exact equality with zero approximation' with no reference
#    can only check self-consistency, which every payload satisfies.
def degenerate_exact_check(payload):
    # Only self-referential exactness can be checked without a reference value.
    return payload == payload

payloads = [0, 1, 42, "Arabic NLP", {"claim": "anything"}, [1, 2, 3]]
results = [degenerate_exact_check(p) for p in payloads]
print("arbitrary payloads accepted by reference-free exact check:", sum(results), "/", len(results))

# 5. Tier/subfield mismatch
print("declared tier:", SPEC["tier"], "| adapter:", SPEC["adapter"], "| verifier dir:", SPEC["verifier_repo"])
print("declared subfield:", SPEC["subfield"], "| title is about Arabic NLP:", "Arabic NLP" in SPEC["title"])
print("title describes retrospective 'lessons, failures, open problems'; no theorem/numeric object:",
      all(w not in SPEC["title"].lower() for w in ["theorem", "bound", "conjecture"]))

assert STATEMENT.endswith("...") and not found and not has_ref and all(results)
print("RESULT: spec has no formalizable target; tier1 exact_numeric_verifier is vacuous/unsatisfiable-by-design.")
