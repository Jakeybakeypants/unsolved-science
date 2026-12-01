from fractions import Fraction


def make_outflow(cos_i, sin_i, age):
    parcels = []
    for index in (-3, -2, -1, 1, 2, 3):
        axial_distance = Fraction(12 * index) / cos_i
        axial_speed = axial_distance / age
        mass = abs(index)
        parcels.append((axial_distance, axial_speed, mass))
    return parcels


def spectral_cube(parcels, cos_i, sin_i):
    cube = {}
    for axial_distance, axial_speed, mass in parcels:
        voxel = (axial_distance * cos_i, Fraction(0), axial_speed * sin_i)
        cube[voxel] = cube.get(voxel, 0) + mass
    return cube


def kinetic_energy(parcels):
    return sum(mass * speed ** 2 / 2 for _, speed, mass in parcels)


def main():
    cos_a, sin_a, age_a = Fraction(4, 5), Fraction(3, 5), Fraction(3)
    cos_b, sin_b, age_b = Fraction(3, 5), Fraction(4, 5), Fraction(16, 3)
    assert cos_a ** 2 + sin_a ** 2 == cos_b ** 2 + sin_b ** 2 == 1
    parcels_a = make_outflow(cos_a, sin_a, age_a)
    parcels_b = make_outflow(cos_b, sin_b, age_b)
    cube_a = spectral_cube(parcels_a, cos_a, sin_a)
    cube_b = spectral_cube(parcels_b, cos_b, sin_b)
    expected = {(12 * k, 0, 3 * k): abs(k) for k in (-3, -2, -1, 1, 2, 3)}
    assert cube_a == cube_b == expected
    difference = sum(abs(cube_a.get(key, 0) - cube_b.get(key, 0)) for key in cube_a.keys() | cube_b.keys())
    energy_a = kinetic_energy(parcels_a)
    energy_b = kinetic_energy(parcels_b)
    assert difference == 0
    assert age_b / age_a == energy_a / energy_b == Fraction(16, 9)
    print(f'Identical spectral cubes with {len(cube_a)} occupied voxels and exact L1 difference {difference}')
    print(f'Ballistic ages A and B: {age_a}, {age_b}. Age ratio B/A: {age_b / age_a}')
    print(f'Kinetic energies A and B: {energy_a}, {energy_b}. Energy ratio A/B: {energy_a / energy_b}')


if __name__ == '__main__':
    main()
