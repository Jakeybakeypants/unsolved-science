from math import exp, isclose


def observe(t, k_product, k_other):
    influx, initial_pool = 10.0, 5.0
    k_total = k_product + k_other
    steady_pool = influx / k_total
    pool = steady_pool + (initial_pool - steady_pool) * exp(-k_total * t)
    total_outflow = k_total * pool
    cumulative_outflow = influx * t + initial_pool - pool
    product_flux = k_product * pool
    return (influx, pool, total_outflow, cumulative_outflow), product_flux


def main():
    baseline = (1.0, 1.0)
    intervention_a = (0.9, 0.1)
    intervention_b = (0.1, 0.9)
    times = [i / 100 for i in range(2001)]
    max_gap = 0.0
    for t in times:
        obs_a, _ = observe(t, *intervention_a)
        obs_b, _ = observe(t, *intervention_b)
        max_gap = max(max_gap, *(abs(a - b) for a, b in zip(obs_a, obs_b)))
    steady = float('inf')
    baseline_obs, baseline_flux = observe(0.0, *baseline)
    # Compute steady states directly so cumulative flow stays finite in the test.
    pool_a = baseline_obs[0] / sum(intervention_a)
    pool_b = baseline_obs[0] / sum(intervention_b)
    flux_a = intervention_a[0] * pool_a
    flux_b = intervention_b[0] * pool_b
    change_a = 100 * (flux_a / baseline_flux - 1)
    change_b = 100 * (flux_b / baseline_flux - 1)
    assert max_gap == 0.0
    assert pool_a == pool_b == 2 * baseline_obs[1]
    assert isclose(change_a, 80.0) and isclose(change_b, -80.0)
    print(f'Max difference across four aggregate observables at {len(times)} times: {max_gap:g}')
    print(f'Steady-state pool: {baseline_obs[1]:g} before, {pool_a:g} after in both models')
    print(f'Target flux: {baseline_flux:g} before, {flux_a:g} after in A ({change_a:+.0f}%), {flux_b:g} after in B ({change_b:+.0f}%)')
    print('The sign of the target-flux change is not identifiable from these observations.')


if __name__ == '__main__':
    main()
