"""PHYS-21224 spec audit: tier1_formal / exact_numeric_verifier applied to an empirical
Alpine Late Pleistocene glaciation-chronology problem.

Stdlib only (fractions, json). The verifier below implements the literal criteria text:
'exact algebraic/numeric verification with zero approximation'. The catalog entry gives
no target quantity, no ground truth and no input schema, so the verifier has nothing to
be checked against. The script shows three consequences.
"""
from fractions import Fraction
import json


def exact_numeric_verifier(payload):
    """Literal reading of the criteria: every claim must hold in exact rational arithmetic."""
    for c in payload["claims"]:
        lhs = Fraction(c["lhs"][0], c["lhs"][1])
        rhs = Fraction(c["rhs"][0], c["rhs"][1])
        if lhs != rhs:
            return False
    return True


# 1) Vacuous tautology passes: no link to glaciation or the source paper is required.
tautology = {"claims": [{"lhs": [1, 1], "rhs": [1, 1]}]}
r1 = exact_numeric_verifier(tautology)

# 2) Two mutually contradictory 'chronologies' both pass.
# The ages are invented, and the verifier cannot tell. Each submission chooses its own
# stage durations (ka) and checks that they sum exactly to a self-chosen total.
chron_4_advances = [Fraction(12), Fraction(15), Fraction(18), Fraction(15)]  # 4 advances
chron_3_advances = [Fraction(20), Fraction(25), Fraction(15)]                # 3 advances


def as_payload(durs, total):
    s = sum(durs)
    return {"claims": [{"lhs": [s.numerator, s.denominator], "rhs": [total, 1]}]}


sub_a = as_payload(chron_4_advances, 60)
sub_b = as_payload(chron_3_advances, 60)
r2a = exact_numeric_verifier(sub_a)
r2b = exact_numeric_verifier(sub_b)
contradict = len(chron_4_advances) != len(chron_3_advances)

# 3) Zero-approximation is physically meaningless for dated glacial landforms.
# Two labs date the same moraine: 24.3 +/- 1.2 ka (OSL) and 25.1 +/- 1.5 ka
# (cosmogenic nuclide). The measurements agree within uncertainty, but the exact check
# rejects the genuine agreement. Rounding or discarding the uncertainty passes the check.
lab1 = Fraction(243, 10)
lab2 = Fraction(251, 10)
honest = {"claims": [{"lhs": [lab1.numerator, lab1.denominator],
                      "rhs": [lab2.numerator, lab2.denominator]}]}
r3_honest = exact_numeric_verifier(honest)
overlap = abs(lab1 - lab2) <= Fraction(12, 10) + Fraction(15, 10)
rounded = {"claims": [{"lhs": [25, 1], "rhs": [25, 1]}]}
r3_gamed = exact_numeric_verifier(rounded)

print("1) tautology accepted (no glaciation content):", r1)
print("2) 4-advance chronology accepted:", r2a, "| 3-advance chronology accepted:", r2b,
      "| mutually contradictory:", contradict)
print("3) honest lab ages |24.3-25.1| = %s ka, within combined uncertainty: %s, exact verifier says: %s"
      % (float(abs(lab1 - lab2)), overlap, r3_honest))
print("   rounded/uncertainty-dropped ages 25==25 accepted:", r3_gamed)
print(json.dumps({"tautology": r1, "A": r2a, "B": r2b, "honest": r3_honest, "gamed": r3_gamed}))

assert r1 and r2a and r2b and contradict
assert (not r3_honest) and overlap and r3_gamed
print("PROOF: the exact verifier accepts vacuous and contradictory claims and rejects consistent data.")
