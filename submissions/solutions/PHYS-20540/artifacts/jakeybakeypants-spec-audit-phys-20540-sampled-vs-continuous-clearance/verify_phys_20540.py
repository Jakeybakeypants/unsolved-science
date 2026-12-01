from fractions import Fraction as F


def telemetry(t, excursion):
    # Return longitudinal and lateral position, velocity, and acceleration.
    z = t / 2 - 1
    if not excursion or abs(z) > 1:
        return (5 * t, F(0), F(5), F(0), F(0), F(0))
    q = 1 - z * z
    return (5 * t, q**3, F(5), -3 * z * q**2, F(3, 2) * q * (5 * z * z - 1), F(0)) if False else (5 * t, q**3, F(5), -3 * z * q**2, F(0), F(3, 2) * q * (5 * z * z - 1))


def main():
    times = tuple(map(F, (-4, 0, 4, 8)))
    straight = tuple(telemetry(t, False) for t in times)
    excursion = tuple(telemetry(t, True) for t in times)
    assert straight == excursion
    limit = F(1, 2)
    sampled = limit - max(abs(row[1]) for row in excursion)
    # On the bump, z is in [-1, 1], so 0 <= (1-z*z)^3 <= 1.
    # The upper bound is attained at t=2; outside the bump y is zero.
    peak_y = telemetry(F(2), True)[1]
    continuous = limit - peak_y
    # Lateral acceleration is a quadratic in w=z*z on [0, 1].
    # Its extrema occur at the endpoints or at w=3/5.
    accel_peak = max(abs(F(3, 2) * (1 - w) * (5 * w - 1))
                     for w in (F(0), F(3, 5), F(1)))
    assert accel_peak == F(3, 2)
    assert (sampled, continuous) == (F(1, 2), F(-1, 2))
    print(f'Identical exact position, velocity, and acceleration at {len(times)} timestamps')
    print(f'Sampled minimum clearance: both {sampled} m (pass)')
    print(f'Continuous minimum clearance: straight {limit} m (pass), excursion {continuous} m (fail)')
    print(f'Excursion peak absolute lateral acceleration: {accel_peak} m/s^2')


if __name__ == '__main__':
    main()
