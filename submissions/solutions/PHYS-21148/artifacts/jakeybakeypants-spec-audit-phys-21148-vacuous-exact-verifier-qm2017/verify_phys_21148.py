from fractions import Fraction
import math

# Literal model of PHYS-21148 verification:
#   tier1_formal / exact_numeric_verifier
#   criteria: 'exact algebraic/numeric verification with zero approximation'
# The catalog statement contains no target quantity, so the only thing a
# verifier can do is check that a submitted identity holds exactly.

def literal_exact_verifier(problem_id, payload):
    """Accept iff lhs == rhs exactly (rational arithmetic, zero tolerance).
    Note that problem_id is never used: nothing ties payload to the problem."""
    lhs = Fraction(payload["lhs"])
    rhs = Fraction(payload["rhs"])
    return lhs == rhs

print("=== 1. Vacuous acceptance (no target observable in the spec) ===")
trivial = {"lhs": "1/2 + 1/2", "rhs": "1"} if False else {"lhs": "1", "rhs": "1"}
ids = ["PHYS-21148", "CS-0001", "MATH-00001", "BIO-12345", "NOT-A-REAL-ID"]
accepted = [literal_exact_verifier(i, trivial) for i in ids]
for i, a in zip(ids, accepted):
    print(f"  problem_id={i:15s} payload=1==1 accepted={a}")
assert all(accepted)
print("  -> a payload with zero heavy-ion content passes for PHYS-21148 AND for any other id.")

print("\n=== 2. Real QM2017 observable cannot be checked 'exactly' ===")
# The KSS bound eta/s = 1/(4 pi) is the standard QGP benchmark discussed in
# heavy-ion reviews. It is irrational, so no Fraction equals it.
kss_float = 1.0 / (4.0 * math.pi)
kss_frac_from_float = Fraction(kss_float)
exact_try = {"lhs": str(kss_frac_from_float), "rhs": str(Fraction(0.0795774715459477))}
print("  1/(4pi) as float        =", repr(kss_float))
print("  literal verifier accepts float-rounded 0.0795774715459477 ?",
      literal_exact_verifier("PHYS-21148", exact_try))
rel_err = abs(kss_float - 0.0795774715459477) / kss_float
print(f"  relative gap to a 16-digit decimal = {rel_err:.2e} (nonzero => 'zero approximation' rejects)")
# Any experimental / lattice extraction of eta/s has uncertainty >> 1e-16.
measured_range = (1.0 * kss_float, 5.0 * kss_float)  # typical hydro-extraction band
print(f"  typical extracted eta/s band: [{measured_range[0]:.4f}, {measured_range[1]:.4f}]"
      f" (width {measured_range[1]-measured_range[0]:.4f}); exact equality is meaningless here")

print("\n=== 3. 'Zero approximation' is implementation-defined (float vs rational) ===")
a = Fraction(0.1 + 0.2)
b = Fraction(0.3)
print("  Fraction(0.1+0.2) == Fraction(0.3) ->", a == b)
print("  Fraction('0.1')+Fraction('0.2') == Fraction('0.3') ->",
      Fraction('0.1') + Fraction('0.2') == Fraction('0.3'))
assert a != b
assert Fraction('0.1') + Fraction('0.2') == Fraction('0.3')
print("  -> the same decimal claim flips accept/reject depending on input encoding.")

print("\nCONCLUSION: the exact verifier is (i) satisfiable by arbitrary trivial identities"
      " unrelated to QM2017, and (ii) incapable of adjudicating the empirical/statistical"
      " observables the source paper concerns. Tier/adapter mismatch confirmed.")
