from fractions import Fraction

STATEMENT = ("Peer-reviewed open frontier (2022, 3 citations) in Engineering > Computer & Software Engineering. "
             "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.")
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, "
            "submitted via reproducible PR.")
TITLE = "Safety Assurance for Automated Driving Systems: Open Problems and Learnings from a Review of Other Domains"

# 1. The spec fixes no target: no theorem, constant, bound, instance or reference value.
import re
nums = re.findall(r"\d+", STATEMENT)
print("numbers in statement:", nums, "(year and citation count only)")
has_target = False
print("title is a qualitative survey title with no formal object:", TITLE)

# 2. Literal exact verifier: it can only compare a payload to a reference.
# The spec gives no reference, so the payload supplies its own.
def exact_verify(payload):
    return Fraction(payload["value"]) == Fraction(payload["expected"])

payload_a = {"claim": "ADS safety is assured by scenario coverage", "value": "1/3", "expected": "2/6"}
payload_b = {"claim": "ADS safety can never be assured", "value": "7", "expected": "7"}
ra, rb = exact_verify(payload_a), exact_verify(payload_b)
print("payload A (claims safety assured) passes:", ra)
print("payload B (claims opposite) passes:", rb)

# 3. Float vs exact is irrelevant because nothing physical is encoded.
print("float 0.1+0.2==0.3:", 0.1 + 0.2 == 0.3, "| exact:", Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10))

vacuous = (not has_target) and ra and rb
print("SPEC DEFECT CONFIRMED (no claim, vacuous tier1 verifier, contradictory payloads both pass):", vacuous)
assert vacuous
