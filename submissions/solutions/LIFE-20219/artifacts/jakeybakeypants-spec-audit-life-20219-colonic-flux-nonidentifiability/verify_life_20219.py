from math import expm1, isclose


# Rates are in arbitrary consistent units. The tracer pool starts at zero.
scenarios = [
    (12.0, 2.0, 0.1, 0.8),
    (100.0, 90.0, 0.8, 0.1),
]
fecal_rate = 0.1
times = (0.0, 0.25, 1.0, 2.0, 5.0, 10.0)
observations = []

for gross_synthesis, intracellular_use, host_rate, degradation_rate in scenarios:
    release = gross_synthesis - intracellular_use
    total_loss_rate = fecal_rate + (host_rate + degradation_rate)
    steady_pool = release / total_loss_rate
    observations.append([
        (pool, fecal_rate * pool)
        for time in times
        for pool in (-steady_pool * expm1(-total_loss_rate * time),)
    ])
    host_flux = host_rate * steady_pool
    degradation_flux = degradation_rate * steady_pool
    fecal_flux = fecal_rate * steady_pool
    assert isclose(gross_synthesis, intracellular_use + release)
    assert isclose(release, host_flux + degradation_flux + fecal_flux)
    print(f'Gross synthesis={gross_synthesis:g}, luminal release={release:g}, '
          f'host uptake={host_flux:g}, luminal degradation={degradation_flux:g}, '
          f'fecal efflux={fecal_flux:g}, steady luminal pool={steady_pool:g}')

for index, observable in enumerate(('Luminal tracer pool', 'Fecal tracer efflux')):
    max_difference = max(abs(a[index] - b[index]) for a, b in zip(*observations))
    assert max_difference < 1e-12
    print(f'{observable}: maximum absolute difference over {len(times)} time points = {max_difference:g}')

synthesis_ratio = scenarios[1][0] / scenarios[0][0]
host_uptake_ratio = scenarios[1][2] / scenarios[0][2]
assert synthesis_ratio > 8 and isclose(host_uptake_ratio, 8)
print(f'Gross synthesis differs {synthesis_ratio:.3f}-fold and steady host uptake differs {host_uptake_ratio:g}-fold. Equal release and total loss make the observable trajectories identical at all times.')
