from fractions import Fraction as F


def simulate(groundwater_share, inputs):
    recession = F(1, 4)
    surface = 80 * (1 - groundwater_share)
    groundwater = 80 * groundwater_share
    observations = []
    baseflow = F(0)
    for water_input in inputs:
        storage = surface + groundwater
        surface_out = recession * surface
        groundwater_out = recession * groundwater
        outlet = surface_out + groundwater_out
        surface += (1 - groundwater_share) * water_input - surface_out
        groundwater += groundwater_share * water_input - groundwater_out
        end_storage = surface + groundwater
        residual = end_storage - storage - water_input + outlet
        assert residual == 0
        assert min(surface, groundwater, surface_out, groundwater_out) >= 0
        observations.append((water_input, storage, outlet, end_storage))
        baseflow += groundwater_out
    return observations, baseflow


inputs = (12, 0, 40, 0, 6, 22, 0, 15)
low, low_baseflow = simulate(F(1, 10), inputs)
high, high_baseflow = simulate(F(9, 10), inputs)
assert low == high
assert len({row[2] for row in low}) > 1
outlet_volume = sum(row[2] for row in low)
low_share = low_baseflow / outlet_volume
high_share = high_baseflow / outlet_volume
assert (low_share, high_share) == (F(1, 10), F(9, 10))
print(f'Identical exact input, storage and outlet records: {len(low)} of {len(inputs)} steps')
print('Maximum absolute water-balance residual in either model: 0')
print(f'Groundwater shares of cumulative outlet flow: {100 * low_share}% vs {100 * high_share}%')
print(f'Baseflow differs by {high_baseflow / low_baseflow}x and {100 * (high_share - low_share)} percentage points')
