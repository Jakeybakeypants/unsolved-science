import math
from fractions import Fraction

# PHYS-20240: 'open problems linking structure, morphology and extrinsic magnetic
# properties in layered nanostructures'. Tier = tier1_formal, adapter =
# exact_numeric_verifier, criteria = 'Lean/Coq proof or exact algebraic/numeric
# verification with zero approximation'. The catalog entry binds no theorem,
# no observable, and no parameter set.

# ---- Part 1: problem-agnostic exact certificate passes the stated criteria ----
# Any true rational identity is 'exact, zero approximation, reproducible'.
cert_lhs = Fraction(1, 3) + Fraction(2, 3)
cert_rhs = Fraction(1, 1)
exact_ok = (cert_lhs == cert_rhs)
print('Part 1: trivial exact identity 1/3+2/3==1 ->', exact_ok,
      '(satisfies the criteria text; nothing ties it to PHYS-20240)')
assert exact_ok

# ---- Part 2: the physical observable is not identifiable from morphology ----
# Neel orange-peel coupling field for a correlated-roughness interface:
# H_N = (pi^2/sqrt2) * (h^2/(lam*tF)) * Mp * exp(-2*pi*sqrt2*tS/lam)
# h = roughness amplitude, lam = roughness wavelength, tF = free-layer thickness,
# tS = spacer thickness, Mp = pinned-layer magnetization.
def HN(h, lam, tF, tS, Mp):
    return (math.pi ** 2 / math.sqrt(2)) * (h * h / (lam * tF)) * Mp * \
        math.exp(-2 * math.pi * math.sqrt(2) * tS / lam)

Mp = 8.0e5      # A/m
tF = 5.0e-9     # m
tS = 3.0e-9     # m
h1, lam1 = 0.5e-9, 10.0e-9
H1 = HN(h1, lam1, tF, tS, Mp)

# A second, very different morphology (4x the wavelength), amplitude solved
# so that the extrinsic property is identical.
lam2 = 40.0e-9
exp2 = math.exp(-2 * math.pi * math.sqrt(2) * tS / lam2)
h2 = math.sqrt(H1 * lam2 * tF * math.sqrt(2) / (math.pi ** 2 * Mp * exp2))
H2 = HN(h2, lam2, tF, tS, Mp)
rel = abs(H2 - H1) / abs(H1)

print('morphology A: h=%.4f nm lam=%.1f nm -> H_N=%.9f A/m' % (h1 * 1e9, lam1 * 1e9, H1))
print('morphology B: h=%.4f nm lam=%.1f nm -> H_N=%.9f A/m' % (h2 * 1e9, lam2 * 1e9, H2))
print('relative difference in H_N = %.3e' % rel)
assert rel < 1e-12 and abs(lam2 - lam1) > 1e-9 and abs(h2 - h1) > 1e-12

# A continuum of morphologies is degenerate in the magnetic observable.
for lam in (5e-9, 10e-9, 20e-9, 40e-9, 80e-9):
    e = math.exp(-2 * math.pi * math.sqrt(2) * tS / lam)
    h = math.sqrt(H1 * lam * tF * math.sqrt(2) / (math.pi ** 2 * Mp * e))
    print('  lam=%5.1f nm -> required h=%.4f nm gives H_N=%.6f A/m' %
          (lam * 1e9, h * 1e9, HN(h, lam, tF, tS, Mp)))

# ---- Part 3: exact vs empirical mismatch ----
# The model involves exp() of an irrational argument; a 'zero approximation'
# check on H_N can never be met with rationals, so any admissible check must
# silently use a float tolerance (here 1e-12), contradicting the criteria.
x = Fraction(3, 10)
print('Part 3: exp(irrational) has no exact rational value; float tolerance is unavoidable.')
print('RESULT: criteria admit problem-agnostic exact certificates and the structure->property map is non-identifiable.')
