from fractions import Fraction as F


def sphere_average(coefficients):
    return sum((a / F(k + 1) for k, a in enumerate(coefficients) if k % 2 == 0), F(0))


# Unit sphere, unit diffusivity, zero solute advection, exterior Stokes flow.
# mu = cos(theta). The common flux is J = 2 + mu.
# The exterior harmonic solution is c = 2/r + mu/(2*r**2).
# Check the zero Laplacian factors and the flux coefficients at r = 1.
modes = ((0, -1, F(2)), (1, -2, F(1, 2)))
for degree, power, amplitude in modes:
    assert power * (power + 1) == degree * (degree + 1)
flux = tuple(-power * amplitude for degree, power, amplitude in modes)
assert flux == (F(2), F(1)) and flux[0] > abs(flux[1])
rate_per_area = sphere_average(flux)


def candidate(mobility_slope):
    # M = 1 + mobility_slope*mu is positive on the whole sphere.
    assert abs(mobility_slope) < 1
    # u_theta = sin(theta)*(B1 + B2*mu), from M times the surface gradient.
    b1 = -modes[1][2]
    b2 = b1 * mobility_slope
    # Force-free translation is minus the average slip vector.
    # Its axial component is the average of (1 - mu**2)*(B1 + B2*mu).
    speed = sphere_average((b1, b2, -b1, -b2))
    # The degree-two radial Stokes mode is B2*(r**-4 - r**-2)*P2(mu).
    # Averaging radial velocities at opposite poles cancels degree one.
    r = F(2)
    even_radial_flow = b2 * (r**-4 - r**-2)
    stresslet_mode = -b2
    return (rate_per_area, speed), stresslet_mode, even_radial_flow


plus = candidate(F(1, 2))
minus = candidate(F(-1, 2))
assert plus[0] == minus[0] == (F(2), F(-1, 3))
assert plus[1:] == (F(1, 4), F(3, 64))
assert minus[1:] == (F(-1, 4), F(-3, 64))
print('Both candidates have the same full flux and exterior concentration fields.')
print(f'Both: reaction rate per unit area = {plus[0][0]}, signed axial speed = {plus[0][1]}')
print(f'M = 1 + mu/2: degree-two far-field coefficient = {plus[1]}, even radial flow at r = 2 = {plus[2]}')
print(f'M = 1 - mu/2: degree-two far-field coefficient = {minus[1]}, even radial flow at r = 2 = {minus[2]}')
print(f'Exact separation in even radial flow = {plus[2] - minus[2]}')
print('This is an identifiability counterexample, not a run of the pending catalog verifier.')
