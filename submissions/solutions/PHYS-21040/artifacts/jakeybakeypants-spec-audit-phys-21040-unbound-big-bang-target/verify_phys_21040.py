from fractions import Fraction as F

# E(a)^2 = Lambda + curvature/a^2 + matter/a^3,
# where E = H/H0 and the present scale factor is one.
bounce = (F(2), F(-1), F(0))
singular = (F(3), F(-4), F(2))

def present(model):
    lam, curv, matter = model
    e2 = lam + curv + matter
    slope = -2 * curv - 3 * matter
    q = -1 - slope / (2 * e2)
    return e2, slope, q

assert present(bounce) == present(singular) == (1, 2, -2)
print('Both models: E(1)^2 = 1, derivative = 2, q(1) = -2')

# The bounce equation is (da/dtau)^2 = 2*a^2 - 1,
# with tau = H0*t. A simple positive root gives a smooth minimum.
lam, curv, matter = bounce
assert matter == 0
turning_a_squared = -curv / lam
assert turning_a_squared == F(1, 2)
assert lam > 0 and curv < 0
assert lam * turning_a_squared == 1  # d^2a/dtau^2 divided by a is lam
print(f'Closed vacuum model: smooth bounce at a^2 = {turning_a_squared}; no a = 0')

# Certify a^3*E^2 = 3*(a-r)^2*(a+2*r) + floor.
lam, curv, matter = singular
r = F(2, 3)
floor = F(2, 9)
certificate = (lam, F(0), -3 * lam * r**2, 2 * lam * r**3 + floor)
assert certificate == (lam, F(0), curv, matter)
assert lam > 0 and r > 0 and floor > 0
# E^2 >= floor/a^3, so the integral of 1/(a*E) from 0 to 1
# is bounded by (2/3)/sqrt(floor). Certify its square exactly.
age_bound_squared = F(2, 3)**2 / floor
assert age_bound_squared == 2
# Dust contributes 3*matter/a^3 to the Ricci scalar in H0^2 units.
ricci_dust_coefficient = 3 * matter
assert ricci_dust_coefficient == 6
print(f'Closed dust model: a^3*E^2 >= {floor}; (H0*age)^2 <= {age_bound_squared}')
print(f'Ricci scalar diverges as {ricci_dust_coefficient}/a^3 in H0^2 units')
print('Opposite past histories proved using exact rational certificates.')
