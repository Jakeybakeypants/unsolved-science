from fractions import Fraction as F


def trajectory(t, detour):
    y = dy = ddy = F(0)
    if detour and 10 <= t <= 20:
        s = (t - 10) / 10
        q = s * (1 - s)
        dq = 1 - 2 * s
        y = 64 * q**3
        dy = F(192, 10) * q**2 * dq
        ddy = F(384, 100) * (q * dq**2 - q**2)
    return (t, y), (F(1), dy), (F(0), ddy)


def distance_squared(t, detour):
    (x, y), _, _ = trajectory(t, detour)
    return (x - 15)**2 + (y - 1)**2


samples = tuple(F(t) for t in (0, 10, 20, 30))
radius = F(1, 4)
assert all(trajectory(t, False) == trajectory(t, True) for t in samples)
sampled_minimum = min(distance_squared(t, True) for t in samples)
assert sampled_minimum == min(distance_squared(t, False) for t in samples) == 26
assert sampled_minimum > radius**2

# The straight path has y = 0 everywhere, so its squared distance is
# (t - 15)**2 + 1, minimized exactly at 15 seconds.
# The detour hits the center at that same time; zero is a global lower bound.
straight_minimum = distance_squared(F(15), False)
detour_minimum = distance_squared(F(15), True)
assert straight_minimum == 1 and detour_minimum == 0
assert detour_minimum < radius**2 < straight_minimum

print('Exact sample checks: both pass at 0, 10, 20, 30 seconds')
print('Position, velocity and acceleration agree at every sample')
print(f'Sampled minimum squared distance: {sampled_minimum} m^2 for both')
print(f'Obstacle radius squared: {radius**2} m^2')
print(f'Continuous minimum squared distance: straight={straight_minimum}, detour={detour_minimum} m^2')
print(f'Continuous signed clearance: straight={1 - radius}, detour={-radius} m')
print('Exact sampled and continuous predicates give different verdicts on the detour')
