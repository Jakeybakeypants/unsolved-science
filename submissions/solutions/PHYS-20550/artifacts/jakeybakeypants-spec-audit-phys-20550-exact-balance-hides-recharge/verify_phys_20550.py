def simulate(recharge):
    # Two equal-area cells; fluxes are mm per month, stocks are mm.
    unsaturated = [100, 100]
    groundwater = [100, 100]
    observations = [(200, 200)]
    basin_recharge = []
    max_residual = 0
    for month in range(12):
        infiltration = 12 if month % 2 == 0 else 8
        evapotranspiration = 4
        pumping = 2
        for cell, flux in enumerate(recharge):
            before = unsaturated[cell] + groundwater[cell]
            unsaturated[cell] += infiltration - evapotranspiration - flux
            groundwater[cell] += flux - pumping
            assert min(unsaturated[cell], groundwater[cell]) > 0
            after = unsaturated[cell] + groundwater[cell]
            residual = after - before - (infiltration - evapotranspiration - pumping)
            max_residual = max(max_residual, abs(residual))
        observations.append(tuple(u + g for u, g in zip(unsaturated, groundwater)))
        basin_recharge.append(sum(recharge) // 2)
    return observations, basin_recharge, max_residual, tuple(12 * flux for flux in recharge)


left = simulate((1, 5))
right = simulate((5, 1))
assert left[:3] == right[:3]
assert left[2] == 0
assert left[0][0] != left[0][-1]
separation = max(abs(a - b) for a, b in zip(left[3], right[3]))
assert separation == 48
print('Identical monthly total storage at both cells:', left[0])
print('Maximum absolute water-balance residual in both histories:', left[2], 'mm')
print('Identical basin-mean recharge each month:', left[1][0], 'mm/month')
print('Annual cell recharge maps:', left[3], 'versus', right[3], 'mm')
print('By the triangle inequality, any single map from these inputs has max cell error of at least', separation // 2, 'mm in one history')
