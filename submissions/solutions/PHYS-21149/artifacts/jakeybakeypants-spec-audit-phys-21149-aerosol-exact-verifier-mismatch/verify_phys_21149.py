"""PHYS-21149 spec audit: tier1_formal / exact_numeric_verifier vs an empirical aerosol-physics problem.

Stdlib only (math, fractions). Shows three defects:
 1. A zero-approximation float check of a physical aerosol quantity is representation-dependent:
    algebraically identical formulas disagree in the last bits.
 2. Two physically incompatible slip-correction models are both exactly verifiable, so exact
    verification has no empirical anchor and cannot tell correct physics from wrong physics.
 3. A trivial identity satisfies 'exact algebraic verification', because the spec names no claim.
"""
from fractions import Fraction

# Physical constants (SI), kept as exact decimal strings
RHO = Fraction('1000')        # particle density kg/m^3
G = Fraction('9.80665')       # m/s^2
MU = Fraction('0.0000181')    # air viscosity Pa s
LAM = Fraction('0.0000000665')  # mean free path m

rho, g, mu, lam = float(RHO), float(G), float(MU), float(LAM)
A_SIMPLE = 2.52


def v_form1(d):
    c = 1.0 + A_SIMPLE * lam / d
    return rho * g * d * d * c / (18.0 * mu)


def v_form2(d):
    c = 1.0 + A_SIMPLE * lam / d
    return (rho * g / (18.0 * mu)) * (d ** 2) * c


def v_form3(d):
    # expanded: (rho g d^2 + A rho g lam d) / (18 mu)
    return (rho * g * d * d + A_SIMPLE * rho * g * lam * d) / (18.0 * mu)


def v_exact(d_frac, a_frac):
    c = 1 + a_frac * LAM / d_frac
    return RHO * G * d_frac * d_frac * c / (18 * MU)


# ---- Defect 1: zero-tolerance equality on floats is representation dependent
N = 5000
mismatch = 0
for k in range(1, N + 1):
    d = k * 1e-8
    a, b, c = v_form1(d), v_form2(d), v_form3(d)
    if not (a == b == c):
        mismatch += 1
print('Defect 1: %d of %d diameters fail zero-tolerance equality between algebraically '
      'identical Stokes+Cunningham formulas' % (mismatch, N))
assert mismatch > 0

# exact rational arithmetic makes the three forms agree identically (checked for a sample)
A_FR = Fraction('2.52')
ok = 0
for k in range(1, 201):
    d = Fraction(k, 10 ** 8)
    e1 = v_exact(d, A_FR)
    e3 = (RHO * G * d * d + A_FR * RHO * G * LAM * d) / (18 * MU)
    ok += (e1 == e3)
print('  exact Fractions: %d of 200 identical -> pass/fail depends on number representation, not physics' % ok)
assert ok == 200

# ---- Defect 2: two incompatible physical models are both exactly verifiable
A_ALT = Fraction('1.257')   # leading Cunningham/Millikan-type coefficient
d = Fraction('0.0000001')   # 0.1 micron particle
v_a = v_exact(d, A_FR)
v_b = v_exact(d, A_ALT)
self_consistent_a = (v_a == v_exact(d, A_FR))
self_consistent_b = (v_b == v_exact(d, A_ALT))
rel = float(abs(v_a - v_b) / v_b)
print('Defect 2: model A(2.52) and model B(1.257) both exactly self-verify (%s, %s); '
      'settling velocities differ by %.1f%% at 0.1 um' % (self_consistent_a, self_consistent_b, 100 * rel))
assert self_consistent_a and self_consistent_b and rel > 0.05

# ---- Defect 3: vacuous exact identity satisfies the stated criteria
trivial = (Fraction(1, 3) + Fraction(2, 3) == 1)
print('Defect 3: trivial exact identity 1/3+2/3==1 accepted as exact algebraic verification:', trivial)
assert trivial

print('RESULT: criteria require zero-approximation proof but the problem has no formal claim, no '
      'observable, no tolerance and no empirical reference; exact checks are gameable or ill-defined.')
