import math
from fractions import Fraction

# PHYS-10101 spec fields (copied from the catalog entry)
STATEMENT = ("can biology be written in terms of fundamental laws? Can fundamental action "
             "principles and symmetries be used to understand biological concepts like robustness, "
             "modularity, evolvability and variability? Quantum and statistical field theory have "
             "been useful in virus evolution, can these techniques be developed to study larger organisms?")
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero "
            "approximation, submitted via reproducible PR.")
SUBFIELD = "Particle & High-Energy Physics"
SOURCE_URL = "https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_physics#Biophysics"


def exact_numeric_verifier(payload):
    # Faithful model of the criteria: exact equality, zero approximation.
    # Nothing in the spec binds the checks to the problem, so the submitter supplies them.
    return all(lhs == rhs for lhs, rhs in payload["checks"])


# Payload A: claims biology IS derivable from fundamental laws, with an unrelated exact identity.
payload_a = {"claim": "Biology is fully derivable from fundamental action principles",
             "checks": [(Fraction(1, 3) * 3, Fraction(1))]}
# Payload B: claims the exact opposite, with the same identity.
payload_b = {"claim": "Biology is NOT derivable from fundamental laws",
             "checks": [(Fraction(1, 3) * 3, Fraction(1))]}

# Payload C: dressed as a 'modularity/robustness symmetry' result. It is only a rational
# rotation (3/5, 4/5) that preserves x^2 + y^2 exactly. It has no biology content.
c, s = Fraction(3, 5), Fraction(4, 5)
x, y = Fraction(1), Fraction(2)
inv0 = x * x + y * y
for _ in range(150):
    x, y = c * x - s * y, s * x + c * y
payload_c = {"claim": "Noether-type symmetry explains biological modularity and robustness",
             "checks": [(x * x + y * y, inv0)]}

res = {}
for name, p in (("A", payload_a), ("B", payload_b), ("C", payload_c)):
    res[name] = exact_numeric_verifier(p)
    print("payload", name, "| claim:", p["claim"], "| verifier accepts:", res[name])

assert res["A"] and res["B"] and res["C"]
print("Contradictory claims A and B both pass -> verifier cannot discriminate any claim.")

# Coverage of the problem's own concepts by the verification criteria
terms = ["robustness", "modularity", "evolvability", "variability", "virus",
         "field theory", "action", "symmetr", "organism", "biolog"]
in_statement = [t for t in terms if t in STATEMENT.lower()]
in_criteria = [t for t in terms if t in CRITERIA.lower()]
print("problem concepts present in statement:", len(in_statement), "of", len(terms))
print("problem concepts present in criteria :", len(in_criteria), "of", len(terms))
assert len(in_criteria) == 0

# Count distinct questions bundled in the statement, each with no observable or threshold
n_questions = STATEMENT.count("?")
print("distinct questions bundled in one statement:", n_questions)
assert n_questions == 3

# Taxonomy mismatch: source section is Biophysics, but the subfield is particle/HEP
anchor = SOURCE_URL.split("#")[-1]
print("source anchor:", anchor, "| catalog subfield:", SUBFIELD)
assert anchor == "Biophysics" and "Particle" in SUBFIELD

print("Pairwise-distinct exact identities accepted:", math.comb(3, 2), "pairs, all indistinguishable by the verifier")
print("CONCLUSION: tier1_formal/exact_numeric_verifier is vacuous for PHYS-10101; any true exact identity passes.")
