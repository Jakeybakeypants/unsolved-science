from fractions import Fraction as Q

G = Q(1000)
yield_strain = Q(1, 50)
peak = Q(1, 10)
probe = Q(9, 100)


def plastic_strain(strain):
    return max(Q(0), strain - yield_strain)


def damage(strain):
    return 1 - yield_strain / strain if strain > yield_strain else Q(0)


def plastic_loading(strain):
    return G * (strain - plastic_strain(strain))


def damage_loading(strain):
    return G * (1 - damage(strain)) * strain


def main():
    grid = [peak * Q(i, 1000) for i in range(1001)]
    errors = [abs(plastic_loading(x) - damage_loading(x)) for x in grid]
    assert max(errors) == 0
    work = sum((b - a) * (plastic_loading(a) + plastic_loading(b)) / 2 for a, b in zip(grid, grid[1:]))
    assert yield_strain in grid
    p = plastic_strain(peak)
    d = damage(peak)
    stored_plastic = G * (peak - p) ** 2 / 2
    stored_damage = G * (1 - d) * peak ** 2 / 2
    dissipated = (work - stored_plastic, work - stored_damage)
    assert dissipated == (Q(8, 5), Q(4, 5))
    assert p < probe < peak
    slope_plastic = G
    slope_damage = G * (1 - d)
    stress_plastic = slope_plastic * (probe - p)
    stress_damage = slope_damage * probe
    assert (stress_plastic, stress_damage) == (10, 18)
    assert (slope_plastic, slope_damage) == (1000, 200)
    print(f'Monotonic ramp: {len(grid)} points, exact maximum stress difference = {max(errors)} Pa')
    print(f'Loading work in both models = {float(work):g} J/m^3')
    print(f'Plastic versus damage dissipation at peak = {float(dissipated[0]):g} versus {float(dissipated[1]):g} J/m^3')
    print(f'Initial unloading slopes = {slope_plastic} versus {slope_damage} Pa')
    print(f'Unloading stresses at strain {float(probe):g} = {stress_plastic} versus {stress_damage} Pa')
    print(f'Strains at first zero stress on unloading = {float(p):g} versus 0')


if __name__ == '__main__':
    main()
