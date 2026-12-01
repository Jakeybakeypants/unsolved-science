from fractions import Fraction as F


def state(t, detour):
    y = vy = ay = F(0)
    if detour and 10 <= t <= 20:
        u = (t - 10) / 10
        z = u * (1 - u)
        w = 1 - 2 * u
        y = 64 * z**3
        vy = 192 * z**2 * w / 10
        ay = 384 * (z * w**2 - z**2) / 100
    return (t, y, F(1), vy, F(0), ay)


def distance_squared(s):
    x, y = s[:2]
    return (x - 15)**2 + (y - 1)**2


times = tuple(F(t) for t in (0, 10, 20, 30))
straight = tuple(state(t, False) for t in times)
detour = tuple(state(t, True) for t in times)
assert straight == detour
radius_squared = F(1, 4)
sampled_min = min(map(distance_squared, straight))
assert sampled_min == 26 > radius_squared

# Straight distance squared is (t - 15)**2 + 1 on the full run.
# For the detour, a zero distance at t=15 is a global minimum.
straight_min = distance_squared(state(F(15), False))
detour_min = distance_squared(state(F(15), True))
assert straight_min == 1 > radius_squared > detour_min == 0

# On the detour, 0 <= z <= 1/4 and abs(w) <= 1.
# Both terms in the acceleration difference are in [0, 1/4].
speed_squared_bound = 1 + (F(192, 10) * F(1, 4)**2)**2
acceleration_bound = F(384, 100) * F(1, 4)
assert speed_squared_bound < 4 and acceleration_bound < 1

print('Identical sampled position, velocity and acceleration at', len(times), 'times')
print('Both satisfy speed < 2 m/s and acceleration magnitude < 1 m/s^2')
print('Exact sampled minimum squared distance, both runs:', sampled_min)
print('Squared exclusion radius:', radius_squared)
print('Exact continuous minimum squared distance, straight:', straight_min)
print('Exact continuous minimum squared distance, detour:', detour_min)
print('Exact snapshot clearance passes both; continuous clearance fails the detour')
