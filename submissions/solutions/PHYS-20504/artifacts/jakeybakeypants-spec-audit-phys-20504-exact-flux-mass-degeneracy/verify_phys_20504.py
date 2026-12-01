from fractions import Fraction as F

# Steady Keplerian thin disc, no self-gravity, zero torque at r=1.
# GM=1, outer radius=4, constant aspect ratio h, x=sqrt(r).
# S=3*pi*Sigma; nu=alpha*h**2*x; S=A*(x-1)/x**2.
# The normalized viscous torque is nu*S*x, and its x derivative is Mdot.
h = F(1, 20)
mdot = F(1, 10**10)

def disc(alpha):
    viscosity_scale = alpha * h**2
    amplitude = mdot / viscosity_scale
    # Exact coefficients of nu*S*x after cancellation, in increasing order.
    torque = (-viscosity_scale * amplitude, viscosity_scale * amplitude)
    # Integrate Mdisc=(2/3)*integral(S*r dr) with r=x**2.
    def primitive(x):
        return F(4, 3) * amplitude * (x**3 / 3 - x**2 / 2)
    return viscosity_scale, amplitude, torque, primitive(F(2)) - primitive(F(1))

fast = disc(F(1, 100))
slow = disc(F(1, 1000))
assert fast[2] == slow[2] == (-mdot, mdot)
for nu_scale, amplitude, (intercept, slope), mass in (fast, slow):
    assert intercept + slope == 0 and slope == mdot
    for x in (F(1), F(5, 4), F(3, 2), F(7, 4), F(2)):
        surface_density = amplitude * (x - 1) / x**2
        assert surface_density >= 0
        assert (nu_scale * x) * surface_density * x == intercept + slope * x
m_small, m_large = fast[3], slow[3]
ratio = m_large / m_small
# With identical flux data, a single mass estimate must serve both models.
# The minimax relative error occurs where the two relative errors coincide.
best_mass = 2 * m_small * m_large / (m_small + m_large)
error = (best_mass - m_small) / m_small
assert error == (m_large - best_mass) / m_large == F(9, 11)
assert ratio == 10
print(f'Exact common mass flux: {mdot}; flux discrepancy: {fast[2][1] - slow[2][1]}')
print(f'Identical torque polynomial coefficients: {fast[2]}')
print(f'Disc masses: {m_small} and {m_large}; exact ratio: {ratio}')
print(f'Best possible worst-case relative mass error from these flux data: {error} ({float(error):.2%})')