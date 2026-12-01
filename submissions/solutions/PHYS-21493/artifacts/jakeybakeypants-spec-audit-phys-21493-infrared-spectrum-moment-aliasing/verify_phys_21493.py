from fractions import Fraction

# Both spectra contain 16 equal-mass, minimally coupled Dirac species.
# Keys are integer charges in units of the same gauge coupling.
spectra = {'A': {1: 15, 3: 1}, 'B': {0: 10, 2: 6}}


def moment(spectrum, power):
    if power == 0:
        return sum(spectrum.values())
    return sum(count * charge ** power for charge, count in spectrum.items())


a, b = spectra.values()
for power in (0, 2, 4, 6):
    print(f'Charge moment {power}: A={moment(a, power)}, B={moment(b, power)}')
assert [moment(a, p) for p in (0, 2, 4)] == [16, 24, 96]
assert [moment(b, p) for p in (0, 2, 4)] == [16, 24, 96]
assert moment(a, 6) - moment(b, 6) == 360

# At fixed mass and spin, each one-loop matter term with p external
# photons has a common kernel times the p-th power of the charge.
# Odd powers do not contribute by charge conjugation.
# The two spinor Euler-Heisenberg coefficients below omit the same
# positive factor g^4 / (1440 pi^2 m^4) in both theories.
quartic = tuple((moment(s, 4), Fraction(7, 4) * moment(s, 4)) for s in (a, b))
assert quartic[0] == quartic[1] == (96, 168)
print(f'Reduced quartic photon coefficients: A={quartic[0]}, B={quartic[1]}')

# Choose the shared mass and coupling so that the integer charge at
# the two-derivative Reissner-Nordstrom extremality threshold is 5/2.
threshold = Fraction(5, 2)
z_a, z_b = (max(map(abs, s)) / threshold for s in (a, b))
assert z_a == Fraction(6, 5) and z_b == Fraction(4, 5)
assert z_a > 1 > z_b
print(f'Maximum extremality-normalized matter charge-to-mass ratio: A={z_a}, B={z_b}')
print('Identical one-loop matter data through four photon insertions; opposite elementary superextremality verdicts.')
