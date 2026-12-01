from math import gamma, isclose, sqrt


def travel_factor(power):
    # Integral from zero to one of (1 - u**power)**(-1/2).
    return gamma(1 + 1 / power) * sqrt(3.141592653589793) / gamma(0.5 + 1 / power)


def impact(load_power, mass, speed, target_e, target_time):
    # Forces on loading and unloading are F_peak times (x / depth)
    # raised to their respective powers. They agree at reversal.
    n = load_power + 1
    q = n / target_e**2
    depth = target_time * speed / (travel_factor(n) + travel_factor(q) / target_e)
    energy_in = 0.5 * mass * speed**2
    peak = n * energy_in / depth
    work_load = peak * depth / n
    work_return = peak * depth / q
    rebound_speed = sqrt(2 * work_return / mass)
    duration = depth * (travel_factor(n) / speed + travel_factor(q) / rebound_speed)
    assert q > n > 1 and 0 < work_return < work_load
    assert isclose(work_load, energy_in, rel_tol=1e-12)
    return rebound_speed / speed, duration, peak, depth, work_load - work_return


def main():
    mass, speed, target_e, target_time = 0.43, 5.0, 0.8, 0.010
    results = [impact(power, mass, speed, target_e, target_time) for power in (1, 3)]
    print(f'Same normal impact: mass={mass} kg, approach speed={speed} m/s')
    for name, (e, duration, peak, depth, loss) in zip(('A', 'B'), results):
        assert isclose(e, target_e, rel_tol=1e-12)
        assert isclose(duration, target_time, rel_tol=1e-12)
        print(f'{name}: restitution={e:.9f}, contact={1000 * duration:.6f} ms, '
              f'peak force={peak:.3f} N, max compression={1000 * depth:.3f} mm, '
              f'energy loss={loss:.6f} J')
    ratio = results[1][2] / results[0][2]
    assert ratio > 1.6
    print(f'Identical restitution and contact duration; B/A peak force = {ratio:.6f}')


if __name__ == '__main__':
    main()
