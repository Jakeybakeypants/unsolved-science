"""PHYS-20469 spec audit repro (stdlib only: fractions, math).

The catalog entry is a literature perspective on computational chemistry software.
It declares tier1_formal / exact_numeric_verifier with the criterion
'exact algebraic/numeric verification with zero approximation', but it defines
no target quantity, no input schema, no reference value and no tolerance policy.
This script models the only checkable semantics (exact equality) and shows:
  1. vacuous claims pass,
  2. an exact-arithmetic claim that is only a variational approximation passes,
  3. 'exact numeric' is ambiguous: float results depend on summation order.
"""
import math
from fractions import Fraction as F


def mock_exact_verifier(lhs, rhs):
    """Only semantics the criteria define: exact equality, zero approximation.
    Note there is no target, so the claimant chooses both sides."""
    return lhs == rhs


print("=== 1. Vacuous / unrelated claims satisfy the stated criteria ===")
vacuous = mock_exact_verifier(F(2), F(1) + F(1))
print("claim '1+1=2' accepted by exact verifier:", vacuous)
h_energy = mock_exact_verifier(-F(1, 2) * 1 / 1, -F(1, 2))
print("claim 'E(H,1s) = -1/2 Hartree' accepted:", h_energy)
assert vacuous and h_energy
print("Neither claim touches any of the paper's three grand-challenge cases.\n")

print("=== 2. Exact arithmetic on an APPROXIMATE physical model passes ===")
# Helium, hydrogenic trial wavefunction with effective charge z:
# E(z) = z^2 - (2Z - 5/8) z, Z = 2  ->  z^2 - (27/8) z


def E(z):
    return z * z - F(27, 8) * z


z_opt = F(27, 16)
assert 2 * z_opt - F(27, 8) == 0  # exact stationarity
E_opt = E(z_opt)
assert E_opt == -F(729, 256)
for dz in (F(1, 1000), F(-1, 1000)):
    assert E(z_opt + dz) > E_opt  # exact minimum check
print("exact variational energy = %s Hartree = %.8f" % (E_opt, float(E_opt)))
E_ref = -2.903724377034  # essentially exact non-relativistic He ground state (Hartree)
err = float(E_opt) - E_ref
print("reference He energy      = %.8f Hartree" % E_ref)
print("model error              = %.6f Hartree = %.3f eV" % (err, err * 27.211386))
accepted = mock_exact_verifier(E_opt, F(-729, 256))
print("zero-approximation exact check accepted:", accepted)
assert accepted and err > 0.05
print("=> 'zero approximation' verification certifies an exact number of an")
print("   approximate model (error > 1.5 eV); spec conflates exactness of")
print("   arithmetic with exactness of the physical quantity.\n")

print("=== 3. 'Exact numeric' is undefined for floats: order dependence ===")
vals_a = [1e16, 1.0, -1e16]
vals_b = [1e16, -1e16, 1.0]
sa = 0.0
for v in vals_a:
    sa += v
sb = 0.0
for v in vals_b:
    sb += v
sx = sum(F(v) for v in vals_a)
print("float sum order A:", sa)
print("float sum order B:", sb)
print("exact rational sum:", sx)
print("0.1+0.2 == 0.3 in float:", 0.1 + 0.2 == 0.3,
      "| as Fractions of the literals:", F(0.1) + F(0.2) == F(0.3))
print("math.fsum order A/B:", math.fsum(vals_a), math.fsum(vals_b))
assert sa != sb and sx == 1
assert (0.1 + 0.2 == 0.3) is False
print("=> Identical mathematical content gives different 'exact' float verdicts")
print("   depending on order/representation; the spec does not fix a number")
print("   format, so the same submission can pass or fail.")
print("\nRESULT: spec admits vacuous passes, conflates exact arithmetic with")
print("physical exactness, and leaves numeric semantics unspecified.")
