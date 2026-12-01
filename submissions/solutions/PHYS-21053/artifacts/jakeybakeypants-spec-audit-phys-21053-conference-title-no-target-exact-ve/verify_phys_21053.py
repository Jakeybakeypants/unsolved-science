import math
from fractions import Fraction

# Spec fields of PHYS-21053 that matter for this audit (copied from the catalog entry).
SPEC = {
    "id": "PHYS-21053",
    "title": "4th International Conference on Unsolved Problems of Noise and Fluctuations in Physics, Biology and High Technology",
    "statement": "Peer-reviewed open frontier (2005, 0 citations) in Physics & Astronomy > Statistical Mechanics & Thermodynamics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
}

# ---------------------------------------------------------------
# 1. The spec contains no mathematical target at all.
# ---------------------------------------------------------------
MATH_TERMS = {"theorem", "conjecture", "equation", "inequality", "bound", "prove",
              "exponent", "lemma", "spectrum", "variance", "distribution", "limit",
              "constant", "function", "integral", "probability"}
text = " ".join([SPEC["title"], SPEC["statement"], SPEC["criteria"]]).lower()
tokens = {t.strip(".,;:()/>-") for t in text.split()}
hits = sorted(MATH_TERMS & tokens)
print("1) well-defined mathematical objects named in title/statement/criteria:", hits)
print("   count =", len(hits))

# ---------------------------------------------------------------
# 2. A faithful model of 'exact algebraic/numeric verification with zero approximation'.
#    The criteria define no target quantity, so the only possible check is
#    'submitted exact numbers are equal'. Any true identity passes.
# ---------------------------------------------------------------
def exact_numeric_verifier(payload):
    # Note: nothing here (or in the spec) ties the payload to PHYS-21053.
    return Fraction(payload["lhs"]) == Fraction(payload["rhs"])

# (a) Pure triviality
trivial = {"claim": "1+1=2", "lhs": str(Fraction(1) + Fraction(1)), "rhs": "2"}

# (b) 'Noise-flavoured' but closed, long-known fact: variance of a 12-step +-1 random walk is exactly 12.
N = 12
sums = [sum(1 if (m >> i) & 1 else -1 for i in range(N)) for m in range(2 ** N)]
mean = Fraction(sum(sums), len(sums))
var = Fraction(sum(s * s for s in sums), len(sums)) - mean ** 2
rw = {"claim": "Var of 12-step random walk = 12", "lhs": str(var), "rhs": "12"}

# (c) Unrelated textbook identity (Basel partial sum vs. itself computed another way)
partial = sum(Fraction(1, k * k) for k in range(1, 30))
basel = {"claim": "partial Basel sum identity", "lhs": str(partial),
         "rhs": str(sum(Fraction(1, k ** 2) for k in range(1, 30)))}

for p in (trivial, rw, basel):
    print("2) payload accepted by exact verifier:", exact_numeric_verifier(p), "|", p["claim"])

# The same payloads are accepted regardless of the problem ID: nothing is problem-specific.
for pid in ("PHYS-21053", "ANY-OTHER-PROBLEM"):
    print("   accepted under id", pid, ":", exact_numeric_verifier(trivial))

# ---------------------------------------------------------------
# 3. 'Zero approximation' is ambiguous for float payloads: tolerance vs exact give different verdicts.
# ---------------------------------------------------------------
def float_verifier(a, b, tol=1e-9):
    return math.isclose(a, b, rel_tol=0, abs_tol=tol)

exact_claim_true = Fraction(1, 3)
exact_claim_false = Fraction(1, 3) + Fraction(1, 10 ** 12)
print("3) float(tol=1e-9) accepts false claim:", float_verifier(float(exact_claim_true), float(exact_claim_false)))
print("   exact rational accepts false claim:", exact_claim_true == exact_claim_false)
print("   0.1+0.2 == 0.3 in floats:", 0.1 + 0.2 == 0.3, "| exact:", Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10))

# ---------------------------------------------------------------
# 4. Tier / adapter mismatch: criteria allow Lean/Coq proofs, adapter only parses numbers.
# ---------------------------------------------------------------
lean_payload = {"proof_file": "artifacts/noise.lean"}
try:
    exact_numeric_verifier(lean_payload)
    print("4) Lean payload handled")
except KeyError as e:
    print("4) exact_numeric_verifier cannot consume a Lean/Coq submission (missing key %s)" % e)

assert len(hits) == 0
assert all(exact_numeric_verifier(p) for p in (trivial, rw, basel))
assert float_verifier(float(exact_claim_true), float(exact_claim_false)) and exact_claim_true != exact_claim_false
print("PROOF: spec names no target; arbitrary true exact identities satisfy the stated criteria.")
