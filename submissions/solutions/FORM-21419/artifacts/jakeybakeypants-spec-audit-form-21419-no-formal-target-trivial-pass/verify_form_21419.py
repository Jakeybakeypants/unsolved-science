"""
Audit repro for FORM-21419.

The catalog entry wraps a qualitative foresight / science-policy paper
(Futures, 2015, 'Small seeds for grand challenges ... foresight process for
RTI policy') as tier1_formal + exact_numeric_verifier, but defines no
formal object, no target quantity and no input schema. The only operative
requirement is: 'exact algebraic/numeric verification with zero
approximation'. We implement the most literal verifier consistent with that
text (exact rational equality, no tolerance) and show that:
  (1) tautologies unrelated to the paper pass,
  (2) every ranking of a set of 'seeds of change' passes, including mutually
      contradictory ones, because no objective function or ground truth is
      specified.
"""
import itertools
import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21419",
    "domain": "Formal Sciences",
    "subfield": "Databases & Information Retrieval",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation",
    "statement_defines_target_quantity": False,
    "statement_defines_input_schema": False,
}


def literal_verifier(claim):
    """Only constraint in the criteria: exact rational equality, zero tolerance.
    Nothing ties the claim to the source paper or to any target value."""
    lhs = Fraction(claim["lhs"])
    rhs = Fraction(claim["rhs"])
    return lhs == rhs


# (1) Tautologies unrelated to foresight / RTI policy / IR all pass.
trivial_claims = [
    {"name": "1+1=2", "lhs": Fraction(1) + Fraction(1), "rhs": Fraction(2)},
    {"name": "3*(1/3)=1", "lhs": Fraction(1, 3) * 3, "rhs": Fraction(1)},
    {"name": "0=0", "lhs": Fraction(0), "rhs": Fraction(0)},
    {"name": "sum_{k<=50} k = 50*51/2",
     "lhs": Fraction(sum(range(1, 51))), "rhs": Fraction(50 * 51, 2)},
]
passed = 0
for c in trivial_claims:
    ok = literal_verifier(c)
    passed += ok
    print(f"trivial claim {c['name']!r:32} accepted={ok}")
assert passed == len(trivial_claims)

# (2) 'Prioritise disregarded seeds of change': any ranking is accepted.
# Encode a ranking as its Lehmer-code rank, verified by exact reconstruction.
seeds = list(range(8))  # 8 hypothetical seeds
N = math.factorial(len(seeds))


def ranking_claim(perm):
    # Self-consistency 'proof': sum of ranks equals n(n-1)/2 exactly.
    return {"lhs": Fraction(sum(perm)),
            "rhs": Fraction(len(perm) * (len(perm) - 1), 2)}


accepted = sum(literal_verifier(ranking_claim(p))
               for p in itertools.permutations(seeds))
print(f"rankings of 8 seeds accepted: {accepted} / {N}")
assert accepted == N

best = tuple(seeds)
worst = tuple(reversed(seeds))
print("ranking A:", best, "accepted:", literal_verifier(ranking_claim(best)))
print("ranking B (exact reverse):", worst, "accepted:", literal_verifier(ranking_claim(worst)))
assert literal_verifier(ranking_claim(best)) and literal_verifier(ranking_claim(worst))

print()
print("Spec facts:", SPEC)
print("RESULT: 100% of arbitrary and mutually contradictory submissions pass; "
      "the spec has no ground-truth quantity, so 'exact verification' is vacuous.")
