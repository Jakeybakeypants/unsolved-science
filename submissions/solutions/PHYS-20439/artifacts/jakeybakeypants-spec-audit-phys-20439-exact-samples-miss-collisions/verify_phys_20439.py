from fractions import Fraction as F


# Time is in seconds and position is in metres.
# A disk vehicle of radius 1/2 moves past a unit disk at the origin.
CONTACT_DISTANCE_SQ = (F(1, 2) + 1) ** 2
CHECKPOINTS = (0, 4, 8, 12, 16)


def state(t, detour):
    t = F(t)
    x = 2 * (t - 6)
    y, vy, ay = F(2), F(0), F(0)
    if detour and 4 <= t <= 8:
        s = (t - 4) / 4
        q = s * (1 - s)
        dq = 1 - 2 * s
        y -= 128 * q ** 3
        vy -= 96 * q ** 2 * dq
        ay -= 48 * (q * dq ** 2 - q ** 2)
    return x, y, F(2), vy, F(0), ay


def squared_margin(st):
    x, y = st[:2]
    return x * x + y * y - CONTACT_DISTANCE_SQ


straight = [state(t, False) for t in CHECKPOINTS]
detour = [state(t, True) for t in CHECKPOINTS]
assert straight == detour
sample_min = min(map(squared_margin, straight))
assert sample_min == F(71, 4) > 0

# The straight route always has y = 2 and reaches x = 0 at t = 6.
# The detour reaches the origin there, attaining the lower bound for any route.
straight_min = squared_margin(state(6, False))
detour_min = squared_margin(state(6, True))
assert straight_min == 4 - CONTACT_DISTANCE_SQ > 0
assert state(6, True)[:2] == (0, 0)
assert detour_min == -CONTACT_DISTANCE_SQ < 0

print('Identical checkpoint positions, velocities and accelerations:', len(CHECKPOINTS))
print('Exact minimum checkpoint squared margin for both routes:', sample_min, 'm^2')
print('Exact continuous minimum squared margin, straight route:', straight_min, 'm^2')
print('Exact continuous minimum squared margin, detour:', detour_min, 'm^2')
print('Checkpoint-only collision check: both pass. Swept-volume check: detour fails.')
