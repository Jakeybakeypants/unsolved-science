from fractions import Fraction as F

# x runs from the coronal footpoint to the loop apex. In normalized
# conduction-only equilibrium, U = (T / T0)^(7/2), flux = -U',
# and U'' = -q. The footpoint has U = 1 and the apex has zero flux.
T0 = 10_000
width = F(1, 10)
power = F(10**7 - 1) / F(3, 4)


def loop(center):
    a, b = center - width / 2, center + width / 2
    q = power / (b - a)
    assert 0 < a < b < 1 and q > 0

    def ramp(x):
        return max(x, F(0))

    def u(x):
        return 1 + power * x - q * (ramp(x - a)**2 - ramp(x - b)**2) / 2

    def flux(x):
        return -power + q * (ramp(x - a) - ramp(x - b))

    deposited = q * (b - a)
    moment = q * (b**2 - a**2) / 2
    assert u(0) == 1 and flux(1) == 0
    assert flux(1) - flux(0) == deposited == power
    assert u(1) - u(0) == moment
    root = next(k for k in range(1, 101) if k**7 == u(1))
    return deposited, flux(0), flux(1), moment, T0 * root**2


low = loop(F(7**7 - 1) / power)
high = loop(F(3, 4))
assert low[:3] == high[:3]
assert low[4] == 490_000 and high[4] == 1_000_000
print('Both profiles: total normalized heat =', low[0], '; footpoint flux =', low[1], '; apex flux =', low[2])
print('First spatial moments:', low[3], 'versus', high[3])
print('Apex temperatures:', low[4], 'K versus', high[4], 'K')
print('Temperature gap:', high[4] - low[4], 'K; all identities checked with exact rational arithmetic')