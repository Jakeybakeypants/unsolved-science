"""PHYS-21199 spec audit repro.

Shows (A) the stated tier1_formal / exact_numeric_verifier criteria have no
target, so contradictory claims are all 'verified', and (B) the paper's actual
subject (visual-acuity thresholds for licensing) lives in notations (decimal,
Snellen, logMAR) that cannot be compared with 'zero approximation'.
"""
from fractions import Fraction
import math


def literal_exact_verifier(claim):
    """Literal reading of the criteria: exact rational equality, zero tolerance.
    Nothing in the spec says what the claim must be about."""
    return Fraction(claim["lhs"]) == Fraction(claim["rhs"])


print("=== A. Vacuity: no target quantity is defined ===")
claims = [
    {"name": "trivial identity 1/2 == 2/4", "lhs": "1/2", "rhs": "2/4"},
    {"name": "'Group-1 min acuity is 1/2'", "lhs": "1/2", "rhs": "1/2"},
    {"name": "'Group-1 min acuity is 4/5' (contradicts previous)", "lhs": "4/5", "rhs": "4/5"},
    {"name": "unrelated arithmetic 7*6 == 42", "lhs": "42", "rhs": "42"},
]
all_pass = True
for c in claims:
    ok = literal_exact_verifier(c)
    all_pass &= ok
    print(f"  {c['name']:58s} -> verified={ok}")
print("  every claim, including mutually contradictory ones, passes:", all_pass)

print()
print("=== B. Same acuity threshold, different 'exact' values by notation ===")
# Decimal 0.5 == Snellen 20/40 == 6/12 : exact rationals
dec = Fraction(1, 2)
sn_20_40 = Fraction(20, 40)
sn_6_12 = Fraction(6, 12)
print("  decimal 0.5 == 20/40 == 6/12 exactly:", dec == sn_20_40 == sn_6_12)

# logMAR 0.3 is the conventional equivalent of decimal 0.5
logmar_dec = Fraction(10 ** (-0.3))
print("  10**-0.3 =", 10 ** (-0.3), "; exactly equals 1/2?", logmar_dec == dec)
print("  true logMAR of decimal 0.5 = log10(2) =", math.log10(2))

# Irrationality: logMAR = n/10^k (finite decimal, n>0) needs 10^n == 2^(10^k);
# LHS divisible by 5, RHS never -> impossible. Brute-force sanity check:
bad = [(n, k) for k in range(0, 4) for n in range(1, 400)
       if 10 ** n == 2 ** (10 ** k)]
print("  finite-decimal logMAR solutions to 10^n == 2^(10^k):", bad,
      "(none => no finite logMAR equals decimal 0.5 exactly)")

# Another conventional equivalence: decimal 0.63 ~ logMAR 0.2 ~ Snellen 20/32
vals = {"decimal 0.63": Fraction(63, 100),
        "Snellen 20/32": Fraction(20, 32),
        "logMAR 0.2 -> 10^-0.2": Fraction(10 ** (-0.2))}
for k, v in vals.items():
    print(f"  {k:24s} = {float(v):.6f}")
lst = [float(v) for v in vals.values()]
print(f"  relative spread among 'equivalent' thresholds: {(max(lst)-min(lst))/min(lst):.3%}")
print("  pairwise exact equality:",
      vals["decimal 0.63"] == vals["Snellen 20/32"],
      vals["decimal 0.63"] == vals["logMAR 0.2 -> 10^-0.2"])

assert all_pass
assert logmar_dec != dec and bad == []
print()
print("RESULT: criteria are vacuous (anything verifies) and, where the paper's")
print("quantities are non-trivial, 'zero approximation' is ill-defined.")
