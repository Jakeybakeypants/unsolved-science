from fractions import Fraction as Q

T = Q(8)
FORWARD_SPEED = Q(5)
EDGE = Q(1, 2)


def state(t, side):
    u = t / T
    z = u * (1 - u)
    y = Q(1, 4) + side * 32 * z**3
    vy = side * 96 * z**2 * (1 - 2 * u) / T
    ay = side * 192 * z * (1 - 5 * z) / T**2
    return (FORWARD_SPEED * t, y, FORWARD_SPEED, vy, Q(0), ay)


def speed_sq(s):
    return s[2]**2 + s[3]**2


# Illustrative route segment, not a reconstruction of the DARPA course.
for t in (Q(0), T):
    assert state(t, -1) == state(t, 1)
    assert abs(state(t, 1)[1]) <= EDGE
    print(f'Checkpoint t={t}: identical (x,y,vx,vy,ax,ay) =', tuple(map(str, state(t, 1))))

# On the whole interval, z = u*(1-u) lies in [0,1/4].
# The two lateral velocities differ only in sign, so their squared
# speeds agree identically, not just at the test times.
peak_bump = 32 * Q(1, 4)**3
safe_range = (Q(1, 4) - peak_bump, Q(1, 4))
assert -EDGE <= safe_range[0] <= safe_range[1] <= EDGE
bad_midpoint = state(T / 2, 1)
assert bad_midpoint[1] == Q(1, 4) + peak_bump
assert bad_midpoint[1] - EDGE == Q(1, 4)
assert speed_sq(bad_midpoint) == speed_sq(state(T / 2, -1))

# Bounds use |1-2*u| <= 1 and |1-5*z| <= 1.
vy_bound = 96 * Q(1, 4)**2 / T
ay_bound = 192 * Q(1, 4) / T**2
assert FORWARD_SPEED**2 + vy_bound**2 < 6**2
assert ay_bound < 1
print(f'Both reach x={FORWARD_SPEED * T} m at t={T} s, with identical speed profiles.')
print(f'Safe lateral range: [{safe_range[0]}, {safe_range[1]}] m inside corridor [{-EDGE}, {EDGE}] m.')
print(f'Unsafe midpoint: y={bad_midpoint[1]} m, exceeding the corridor by {bad_midpoint[1] - EDGE} m.')
print(f'Both stay below 6 m/s and have acceleration magnitude at most {ay_bound} m/s^2.')
print('All comparisons are exact rational arithmetic.')
