from math import isclose

# Synthetic equilibrium CO2 isotherms at 298.15 K.
# Each site is (capacity in mmol/g, affinity in inverse bar).
materials = {
    'uniform sites': ((8.0, 1.0),),
    'mixed sites': ((4.0, 0.01), (4.0, 100.0)),
}
p_high, p_low = 1.0, 0.1
working_target = 2.0  # Illustrative target, not a catalog threshold.


def uptake(sites, pressure):
    return sum(capacity * affinity * pressure / (1.0 + affinity * pressure)
               for capacity, affinity in sites)


results = []
for name, sites in materials.items():
    assert all(capacity > 0 and affinity > 0 for capacity, affinity in sites)
    saturation = sum(capacity for capacity, affinity in sites)
    high = uptake(sites, p_high)
    low = uptake(sites, p_low)
    working = high - low
    results.append((saturation, high, working))
    print(f'{name}: saturation={saturation:.6f}, q(1 bar)={high:.6f}, '
          f'q(0.1 bar)={low:.6f}, working capacity={working:.6f} mmol/g')

first, second = results
assert isclose(first[0], second[0], rel_tol=0.0, abs_tol=1e-12)
assert isclose(first[1], second[1], rel_tol=0.0, abs_tol=1e-12)
assert first[2] > working_target > second[2]
ratio = first[2] / second[2]
assert isclose(ratio, 9.1, rel_tol=1e-12)
print(f'Identical saturation and high-pressure uptake, but a {ratio:.1f}x difference '
      f'in working capacity and opposite outcomes at {working_target:.1f} mmol/g.')
