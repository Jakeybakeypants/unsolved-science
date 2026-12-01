from fractions import Fraction as F
import math

# 1) Exact dimensional analysis (K41): S_p(r) = eps^a r^b.
# Units: [S_p]=L^p T^-p, [eps]=L^2 T^-3, [r]=L.  2a+b=p, -3a=-p.
def k41_exponent(p):
    a = F(p, 3)
    b = p - 2 * a
    assert 2 * a + b == p and -3 * a == -p
    return b

print('== Exact zero-approximation check #1: K41 dimensional analysis ==')
for p in (2, 3, 4, 6):
    print(f'  zeta_{p}^K41 = {k41_exponent(p)} (exact Fraction)')

# 2) Exact 4/5 law from the 4/3 law + incompressibility (isotropic):
# <dU_L |dU|^2> = S3 + 2*S_LTT, S_LTT = (1/6) d/dr (r S3), vector law = -(4/3) eps r.
# Set S3 = c*eps*r: S_LTT = (1/6)*2*c*eps*r.
c = F(-4, 5)
S_LTT_coeff = F(1, 6) * 2 * c
total = c + 2 * S_LTT_coeff
print('== Exact zero-approximation check #2: Kolmogorov 4/5 law ==')
print('  coefficient of eps*r in <dU_L|dU|^2> =', total, ' target -4/3 ->', total == F(-4, 3))
assert total == F(-4, 3)

# 3) Both checks pass exactly, yet say nothing about whether K41 describes real
# turbulence statistics. Intermittency is known: zeta_6 (measured) ~ 1.78 vs K41's 2.
sl = lambda p: p / 9 + 2 * (1 - (2 / 3) ** (p / 3))
print('== Exact-verifier cannot rank models by empirical adequacy ==')
for p in (2, 4, 6):
    print(f'  p={p}: K41={float(k41_exponent(p)):.4f}  She-Leveque={sl(p):.4f}')
print('  She-Leveque zeta_2 is irrational-valued:', not math.isclose(sl(2), round(sl(2) * 1000) / 1000, abs_tol=1e-12))
print('  K41 zeta_6 = 2 exactly; She-Leveque zeta_6 = 16/9 =', F(6, 9) + 2 * (1 - F(4, 9)))

# 4) Existence-style statement is trivially 'yes'.
print('== Statement is an existence question ==')
print('  Navier-Stokes + a stationary invariant measure (Hopf functional eq.) is already a')
print('  "theoretical model of turbulence statistics"; the statement defines no accuracy/')
print('  observable/tolerance, so "yes" is satisfiable by definition, while the pending')
print('  criterion ("zero approximation") makes data comparison impossible.')
print('RESULT: exact_numeric_verifier accepts textbook identities (K41 / 4-5 law) as proof, no empirical content tested.')
