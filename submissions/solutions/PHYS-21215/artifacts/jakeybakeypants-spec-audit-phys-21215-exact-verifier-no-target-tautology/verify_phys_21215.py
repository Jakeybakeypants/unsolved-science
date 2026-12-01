from fractions import Fraction as F

# PHYS-21215: catalog entry wraps a broad porescale review (rain, snow, frozen soil, geohazards).
# It is tagged tier1_formal / exact_numeric_verifier / 'zero approximation'.
# The entry defines no target quantity, no input schema and no accepted constants.

T0 = F(27315, 100)      # K
rho = F(917)            # kg/m^3, ice
L = F(334000)           # J/kg

def dT(sigma, r):
    # simplified Gibbs-Thomson freezing-point depression for a spherical ice-water interface
    return 2 * sigma * T0 / (rho * L * r)

# 1) Tautological 'exact verification' passes for any radius and says nothing about the open questions
sigma = F(33, 1000)
radii = [F(k, 10**9) for k in range(1, 1001)]
const = 2 * sigma * T0 / (rho * L)
taut_ok = all(dT(sigma, r) * r == const for r in radii)
print('1) tautological exact identity holds for all 1000 radii:', taut_ok)

# 2) Non-identifiability: literature-range sigma_iw gives mutually contradictory exact results,
#    and each passes an exact check against itself.
r = F(50, 10**9)
res = {}
for s in (F(20, 1000), F(33, 1000), F(40, 1000)):
    d = dT(s, r)
    self_consistent = (d * r * rho * L / (2 * T0) == s)
    res[s] = d
    print('2) sigma=%s N/m -> dT=%.4f K exact-self-consistent=%s' % (s, float(d), self_consistent))
ratio = res[F(40, 1000)] / res[F(20, 1000)]
print('   max/min predicted depression ratio:', ratio)

# 3) 'Zero approximation' is undefined for floats: identical physics fails bitwise equality
def dT_f(s, r):
    return 2.0 * s * 273.15 / (917.0 * 334000.0 * r)

c_f = 2.0 * 0.033 * 273.15 / (917.0 * 334000.0)
mismatch = sum(1 for k in range(1, 1001) if dT_f(0.033, 1e-9 * k) * (1e-9 * k) != c_f)
print('3) float zero-tolerance mismatches out of 1000 (same formula):', mismatch)
print('   0.1+0.2==0.3 float:', 0.1 + 0.2 == 0.3, ' Fraction:', F(1, 10) + F(2, 10) == F(3, 10))

assert taut_ok and ratio == 2 and mismatch > 0
print('PROOF: exact verifier accepts vacuous identities and contradictory constants; no scientific target is encoded.')
