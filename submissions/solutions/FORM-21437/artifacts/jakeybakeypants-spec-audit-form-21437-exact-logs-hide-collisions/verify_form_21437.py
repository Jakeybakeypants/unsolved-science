from fractions import Fraction as F

R = F(1, 2)


def position(t, side):
    return 2 * (t - 1), side * (t * (2 - t)) ** 2


def velocity(t, side):
    return F(2), side * 4 * t * (2 - t) * (1 - t)


def squared_distance(point):
    x, y = point
    return x * x + (y - 1) ** 2


def telemetry(side):
    return tuple((t, position(t, side), velocity(t, side)) for t in (F(0), F(2)))


safe_log = telemetry(-1)
unsafe_log = telemetry(1)
assert safe_log == unsafe_log
sample_d2 = tuple(squared_distance(p) for _, p, _ in safe_log)
assert sample_d2 == (F(5), F(5))
assert all(d2 > R * R for d2 in sample_d2)

# The upper path hits the obstacle center at t = 1.
unsafe_d2 = squared_distance(position(F(1), 1))
assert unsafe_d2 == 0

# For every real t, the lower path has y = -b with b a square.
# Its squared distance is x*x + (1+b)**2, hence at least 1.
# This bound is analytic, not a clearance estimate from a grid.
safe_d2_lower = F(1)
assert safe_d2_lower > R * R > unsafe_d2

print('Identical exact time, position and velocity records:', safe_log == unsafe_log)
print('Observed squared distances:', tuple(map(str, sample_d2)))
print('Obstacle radius squared:', R * R)
print('Lower path: minimum squared distance at least', safe_d2_lower)
print('Upper path: minimum squared distance exactly', unsafe_d2)
print('Same verifier input, opposite continuous-time collision labels')
