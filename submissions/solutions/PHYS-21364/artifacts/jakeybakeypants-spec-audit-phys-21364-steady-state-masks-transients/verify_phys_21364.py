from math import exp, fsum, isclose, pi


def slab_observables(diffusivity, partition, thickness, time):
    # Initially empty slab with constant donor concentration and a perfect sink.
    # Concentration and all model parameters use synthetic units.
    permeability = diffusivity * partition / thickness
    diffusion_time = thickness**2 / diffusivity
    time_lag = diffusion_time / 6.0
    decay = pi**2 * time / diffusion_time
    transient_sum = fsum(
        (-1)**n * exp(-decay * n**2) / n**2 for n in range(1, 81)
    )
    # Integrated receiver flux divided by steady-state flux times elapsed time.
    normalized_delivery = (
        time - time_lag - 2.0 * diffusion_time * transient_sum / pi**2
    ) / time
    return permeability, time_lag, normalized_delivery


def main():
    fast = slab_observables(1.0, 0.01, 1.0, 1.0)
    slow = slab_observables(0.04, 0.25, 1.0, 1.0)
    for label, (permeability, lag, delivery) in [('Fast slab', fast), ('Slow slab', slow)]:
        print(f'{label}: permeability={permeability:.8f}, time lag={lag:.8f}, normalized delivery at t=1={delivery:.8g}')
    relative_error = abs(fast[0] - slow[0]) / fast[0]
    lag_ratio = slow[1] / fast[1]
    delivery_ratio = fast[2] / slow[2]
    print(f'Steady-state relative error: {relative_error:.2%}')
    print(f'Time lag ratio: {lag_ratio:.1f}x')
    print(f'Cumulative receiver delivery ratio at t=1: {delivery_ratio:.1f}x')
    assert isclose(relative_error, 0.0, abs_tol=1e-14)
    assert isclose(lag_ratio, 25.0)
    assert fast[2] > 0.8 and 0.0 < slow[2] < 0.01
    assert delivery_ratio > 100.0


if __name__ == '__main__':
    main()
