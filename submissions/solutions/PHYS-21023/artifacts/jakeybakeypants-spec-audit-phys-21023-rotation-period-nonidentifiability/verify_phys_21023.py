from fractions import Fraction as Q

# Integrate over the unit projected disk with area normalized to one.
# The observer sees x = sqrt(1 - y*y - z*z). Radial integration gives
# mean x = 2/3, mean x*x = 1/2, mean y*y = 1/4.
# Reflection in y gives mean y = mean x*y = 0.
mean_x = Q(2, 3)
mean_x2 = Q(1, 2)
mean_y2 = Q(1, 4)

# Surface brightness maps in each star's rotating frame:
# A: 1 + a*x; B: 1 + b*(x*x - y*y).
a, b = Q(3, 16), Q(1, 2)
period_a, period_b = Q(10), Q(20)
assert period_b == 2 * period_a
assert 1 - a > 0 and 1 - b > 0

# Disk-integrated harmonic amplitudes for the two maps.
amp_a = a * mean_x
amp_b = b * (mean_x2 - mean_y2)
assert amp_a == amp_b == Q(1, 8)
# A integrates to 1 + amp_a*cos(2*theta).
# B integrates to 1 + amp_b*(cos(theta)**2 - sin(theta)**2).
# Equal coefficients and the double-angle identity prove equality for all times.

max_gap = Q(0)
for k in range(-128, 129):
    u = Q(k, 17)
    c, s = (1 - u*u) / (1 + u*u), 2*u / (1 + u*u)
    assert c*c + s*s == 1
    c_fast = (1 - 6*u*u + u**4) / (1 + u*u)**2
    flux_a = 1 + a * mean_x * c_fast
    flux_b = 1 + b * (mean_x2 - mean_y2) * (c*c - s*s)
    max_gap = max(max_gap, abs(flux_a - flux_b))
assert max_gap == 0

print(f'Material rotation periods: {period_a} and {period_b} days; ratio = {period_b / period_a}')
print(f'Positive surface-brightness lower bounds: {1 - a} and {1 - b}')
print(f'Common flux: mean 1, semiamplitude {amp_a}, minimum period 10 days')
print(f'Maximum exact flux gap across 257 rational phases: {max_gap}')
print('Equal harmonic coefficients prove identical flux at every time.')
