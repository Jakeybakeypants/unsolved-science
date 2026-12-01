from cmath import sqrt as complex_sqrt
from math import erfc, isclose, sqrt


def wavenumber(omega, diffusivity, relaxation):
    return complex_sqrt((relaxation * omega**2 + 1j * omega) / diffusivity)


# A calibrated harmonic boundary drive in a homogeneous half-space.
# D has units of m^2/s, tau has units of s, and omega has units of rad/s.
omega = 1.0
d_cattaneo = 1.0
tau = 1.0
k_c = wavenumber(omega, d_cattaneo, tau)
# Choose a positive Fourier diffusivity with exactly the same phase slope.
d_fourier = omega / (2.0 * k_c.real**2)
k_f = wavenumber(omega, d_fourier, 0.0)
v_c = omega / k_c.real
v_f = omega / k_f.real
front_c = sqrt(d_cattaneo / tau)

print(f'Drive frequency: {omega:.1f} rad/s')
print(f'Phase speeds (m/s): Cattaneo={v_c:.9f}, Fourier={v_f:.9f}')
print(f'Absolute phase-speed difference (m/s): {abs(v_c - v_f):.3e}')
print(f'Attenuation coefficients (1/m): Cattaneo={k_c.imag:.9f}, Fourier={k_f.imag:.9f}')
print(f'Ideal signal fronts: Cattaneo={front_c:.9f} m/s, Fourier=no finite front')
assert isclose(k_c.real, k_f.real, rel_tol=1e-14)
assert isclose(v_c, v_f, rel_tol=1e-14)
assert abs(k_c.imag - k_f.imag) > 0.6
assert abs(v_c - front_c) > 0.08

# With zero initial perturbation, apply a unit step at the boundary.
# The Cattaneo response vanishes outside its characteristic cone.
# The Fourier half-space solution is positive for every finite x and t > 0.
x, t = 2.0, 0.5
assert x > front_c * t
cattaneo_response = 0.0
fourier_response = erfc(x / sqrt(4.0 * d_fourier * t))
print(f'Unit-step response at x={x:.1f} m, t={t:.1f} s: Cattaneo={cattaneo_response:.9f}, Fourier={fourier_response:.9f}')
assert fourier_response > 0.001
