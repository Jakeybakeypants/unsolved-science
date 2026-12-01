from fractions import Fraction as Q

# Illustrative UAM separation test, not an implementation of a deployed verifier.
# Units are meters and seconds. Each state contains position, velocity, acceleration.
def state(t, second=False, unsafe=False):
    t = Q(t)
    y = Q(40 if second else 0)
    vy = ay = Q(0)
    if second and unsafe and 20 <= t <= 40:
        u = (t - 20) / 20
        w = 4 * u * (1 - u)
        y -= 40 * w**3
        vy = -24 * w**2 * (1 - 2 * u)
        ay = 12 * w**2 - Q(48, 5) * w
    return ((10 * t, y, Q(120)), (Q(10), vy, Q(0)), (Q(0), ay, Q(0)))


def separation(t, unsafe):
    # Equal along-track positions and altitudes make this Euclidean separation.
    return abs(state(t, True, unsafe)[0][1] - state(t)[0][1])


samples = (0, 20, 40, 60)
threshold = Q(20)
for t in samples:
    assert state(t, True, False) == state(t, True, True)

# Inside the excursion, 0 <= w <= 1, so separation is nonnegative.
# At its midpoint w = 1, so the zero observed there is the global minimum.
# Outside the excursion, both cases retain a constant 40 m separation.
continuous_min = (separation(0, False), separation(30, True))
sampled_min = tuple(min(separation(t, case) for t in samples) for case in (False, True))
assert sampled_min == (40, 40)
assert continuous_min == (40, 0)
assert all(d >= threshold for d in sampled_min)
assert continuous_min[1] < threshold <= continuous_min[0]

# Squared lateral speed is 576*w**4*(1-w), maximized at w = 4/5.
w = Q(4, 5)
peak_speed_squared = 100 + 576 * w**4 * (1 - w)
# Check the endpoints and stationary point of the acceleration quadratic.
peak_accel = max(abs(12 * w**2 - Q(48, 5) * w) for w in (Q(0), Q(2, 5), Q(1)))
assert peak_speed_squared < 13**2
assert peak_accel == Q(12, 5) < 3
print('Threshold: 20 m; all sampled positions, velocities, and accelerations match exactly.')
print('Exact sampled minimum, safe / unsafe: {} / {} m; both pass.'.format(*sampled_min))
print('Exact continuous minimum, safe / unsafe: {} / {} m; only the safe case passes.'.format(*continuous_min))
print('Unsafe case reaches zero separation at t = 30 s, with peak speed below 13 m/s and peak acceleration {} m/s^2.'.format(peak_accel))
