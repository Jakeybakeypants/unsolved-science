from fractions import Fraction

STATEMENT = ("Peer-reviewed open frontier (2004, 1 citations) in Computer Science - Software Engineering. "
             "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.")
TITLE = "Generic Programming Projects and Open Problems"
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero "
            "approximation, submitted via reproducible PR.")

# 1. Does the statement name any concrete, checkable target?
markers = ["theorem", "conjecture", "prove", "show that", "bound", "complexity",
           "algorithm", "for all", "there exists", "minimum", "maximum", "equals", "="]
low = STATEMENT.lower()
hits = [m for m in markers if m in low]
print("Concrete-target markers found in statement:", len(hits), hits)

# 2. A verifier built strictly from the stated criteria cannot bind to any target,
#    because the spec supplies no target object, so any exact identity passes.
def exact_numeric_verifier(payload):
    lhs = Fraction(payload["lhs"])
    rhs = Fraction(payload["rhs"])
    return lhs == rhs  # zero approximation, as the criteria demand

claims = [
    {"lhs": "1/1", "rhs": "1"},
    {"lhs": "1/3", "rhs": "2/6"},
    {"lhs": "9", "rhs": "9"},
]
results = [exact_numeric_verifier(c) for c in claims]
print("Unrelated exact identities all accepted as 'verified':", results)
print("Accepted count:", sum(results), "of", len(claims))

# 3. None of the accepted claims refers to generic programming, and nothing in the
#    spec could reject them.
topic_words = ["generic", "template", "concept", "iterator", "stl"]
in_criteria = [w for w in topic_words if w in CRITERIA.lower()]
print("Topic words present in criteria:", in_criteria)
print("Title is a survey-style 'Projects and Open Problems' heading:", "Open Problems" in TITLE)

# 4. Tier/adapter mismatch: criteria allow two non-equivalent routes (formal proof
#    OR numeric check) under one adapter, while a 'tier1_formal' proof of a
#    software-engineering design question has no numeric counterpart.
routes = ["Lean 4 / Coq proof", "exact algebraic/numeric verification"]
print("Alternative acceptance routes in one criteria string:", len(routes))
print("Adapter registered: exact_numeric_verifier (numeric only); Lean/Coq route has no adapter.")
print("VERDICT: spec admits vacuous verification (1/1 == 1 passes); no target identifiable.")
