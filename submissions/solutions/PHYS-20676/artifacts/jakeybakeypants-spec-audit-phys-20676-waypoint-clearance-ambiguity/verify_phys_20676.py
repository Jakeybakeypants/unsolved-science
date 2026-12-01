from fractions import Fraction


def position(amplitude, t):
    return 10 * t, amplitude * (t * (1 - t)) ** 2


def velocity(amplitude, t):
    return 10, 2 * amplitude * t * (1 - t) * (1 - 2 * t)


def score(amplitude):
    road_half_width = Fraction(2)
    vehicle_radius = Fraction(1)
    waypoints = {Fraction(0): (0, 0), Fraction(1): (10, 0)}
    waypoint_error = max(
        max(abs(actual - target) for actual, target in zip(position(amplitude, t), expected))
        for t, expected in waypoints.items()
    )
    assert all(velocity(amplitude, t) == (10, 0) for t in waypoints)
    # On [0, 1], t * (1 - t) = 1/4 - (t - 1/2)**2 lies in [0, 1/4].
    # For these nonnegative amplitudes the maximum lateral position is attained at t = 1/2.
    assert amplitude >= 0
    peak_lateral = amplitude * Fraction(1, 16)
    assert position(amplitude, Fraction(1, 2))[1] == peak_lateral
    center_clearance = road_half_width - peak_lateral
    footprint_clearance = center_clearance - vehicle_radius
    return waypoint_error, center_clearance, footprint_clearance


straight = score(0)
bulging = score(24)
assert straight == (0, 2, 1)
assert bulging == (0, Fraction(1, 2), Fraction(-1, 2))
for label, (error, center, footprint) in [('straight', straight), ('bulging', bulging)]:
    print(f'{label}: waypoint error = {error} m, minimum center clearance = {center} m, minimum footprint clearance = {footprint} m')
print('Both trajectories match endpoint positions and velocities exactly. The bulging trajectory crosses the corridor boundary by 1/2 m at t = 1/2.')
