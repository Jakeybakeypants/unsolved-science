from fractions import Fraction

# Countermodels, not measured gauge-block data. Pressure is in Pa,
# effective loaded area is in m^2, and normal pull-off force is in N.
# Assume an ideal sealed interior at zero absolute pressure and a fixed
# contact state. Each model allocates a fraction w of the reference
# traction to the pressure difference and the remainder to adhesion.
p_ref = 100_000
areas = tuple(Fraction(n, 10_000) for n in (1, 2, 4))
weights = (Fraction(0), Fraction(1, 2), Fraction(1))


def traction(p_ext, w):
    return w * p_ext + (1 - w) * p_ref


def pull_off(p_ext, area, w):
    return area * traction(p_ext, w)


# Equality of the traction coefficients proves equality for every area,
# not just the three areas used for illustration.
assert {traction(p_ref, w) for w in weights} == {p_ref}
print('Model order: adhesion only, half pressure at reference, pressure only')
print('Reference pressure 100000 Pa: exact pull-off forces in N')
for area in areas:
    forces = [pull_off(p_ref, area, w) for w in weights]
    assert len(set(forces)) == 1
    print(f'  area {area * 10_000} cm^2: ' + ', '.join(map(str, forces)))

print('Fixed area 1 cm^2: exact pull-off forces in N under a pressure change')
for pressure, expected in ((50_000, (10, Fraction(15, 2), 5)), (0, (10, 5, 0))):
    forces = tuple(pull_off(pressure, areas[0], w) for w in weights)
    assert forces == expected
    print(f'  {pressure} Pa: ' + ', '.join(map(str, forces)))
print('Exact agreement at one pressure, even over all areas, does not identify the pressure contribution.')
