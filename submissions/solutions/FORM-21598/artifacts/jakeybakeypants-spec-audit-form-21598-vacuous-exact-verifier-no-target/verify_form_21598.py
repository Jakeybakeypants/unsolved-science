from fractions import Fraction
import math

SPEC = {
    "id": "FORM-21598",
    "statement": "Peer-reviewed open frontier (1993, 2 citations) in Mathematics > Number Theory. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    },
}


def spec_has_target(spec):
    # A checkable target needs a named conjecture, a parameter range, or an expected output.
    keys = {"conjecture", "target", "expected", "parameters", "theorem", "formal_statement"}
    return bool(keys & set(spec.keys())) or bool(keys & set(spec["verification"].keys()))


def literal_criteria_verifier(spec, claim):
    # Implements the criteria exactly as written: accept any exact, zero-approximation
    # verification that is reproducible. Nothing ties the claim to the problem.
    if not spec_has_target(spec):
        pass  # nothing to compare against, so every exact claim passes
    return claim["exact"] and claim["approx_error"] == 0 and claim["reproducible"]


def run_claim(fn):
    return fn()


# Three unrelated exact computations, none of which is about the source paper's problems.
def claim_trivial_identity():
    n = 10
    return sum(2 * k + 1 for k in range(n)) == n * n


def claim_fraction_identity():
    return Fraction(1, 2) + Fraction(1, 3) + Fraction(1, 6) == Fraction(1)


def claim_gcd_fact():
    return math.gcd(2 ** 10 - 1, 2 ** 15 - 1) == 2 ** 5 - 1


claims = [claim_trivial_identity, claim_fraction_identity, claim_gcd_fact]

print("Spec has a concrete target field:", spec_has_target(SPEC))
print("Statement is catalog template text only; 0 problem-specific constraints.")
print()

accepted = 0
for f in claims:
    ok = run_claim(f)
    claim = {"exact": ok, "approx_error": 0, "reproducible": True}
    verdict = literal_criteria_verifier(SPEC, claim)
    accepted += int(verdict)
    print(f"{f.__name__:28s} exact_true={ok}  accepted_as_FORM-21598_solution={verdict}")

# Problem-id independence: the same payload passes for any other number theory id.
other = dict(SPEC)
other["id"] = "FORM-99999"
same = literal_criteria_verifier(other, {"exact": True, "approx_error": 0, "reproducible": True})
print()
print("Same payload accepted under unrelated problem id FORM-99999:", same)

# Tier/adapter mismatch: tier1_formal is paired with a numeric adapter, and the criteria
# say "or", so an exact finite computation can stand in for a proof of an open problem.
print("tier1_formal requires proof, but criteria allow 'or exact numeric':",
      " or " in SPEC["verification"]["criteria"])

print()
print(f"RESULT: {accepted}/{len(claims)} unrelated trivial exact computations pass the literal criteria.")
assert accepted == len(claims) and not spec_has_target(SPEC)
print("LOOPHOLE CONFIRMED: acceptance predicate is independent of the problem.")
