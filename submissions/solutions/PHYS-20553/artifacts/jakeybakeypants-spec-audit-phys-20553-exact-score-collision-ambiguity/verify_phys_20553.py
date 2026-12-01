from fractions import Fraction
from math import isqrt


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def distance_squared_to_segment(center, a, b):
    direction = sub(b, a)
    offset = sub(center, a)
    t = Fraction(dot(offset, direction), dot(direction, direction))
    t = max(Fraction(0), min(Fraction(1), t))
    residual = tuple(w - t * v for w, v in zip(offset, direction))
    return dot(residual, residual)


def result(route, center):
    times = (0, 5, 10)
    lengths = []
    distances = []
    for a, b in zip(route, route[1:]):
        delta = sub(b, a)
        squared = dot(delta, delta)
        length = isqrt(squared)
        assert length * length == squared
        lengths.append(length)
        distances.append(distance_squared_to_segment(center, a, b))
    speeds = tuple(Fraction(length, end - start) for length, start, end in zip(lengths, times, times[1:]))
    endpoint_score = dot(sub(route[-1], (3, 0)), sub(route[-1], (3, 0)))
    signature = (route[0], route[-1], times[-1], sum(lengths), speeds, endpoint_score)
    return signature, min(distances)


upper = ((-3, 0), (0, 4), (3, 0))
lower = ((-3, 0), (0, -4), (3, 0))
radius_squared = 1
upper_score, upper_distance = result(upper, (0, 4))
lower_score, lower_distance = result(lower, (0, 4))
other_score, other_distance = result(upper, (0, -4))
assert upper_score == lower_score == other_score
assert upper_distance == 0 and lower_distance == other_distance == 25
assert upper_distance <= radius_squared < lower_distance
print('Exact shared signature: start, finish, duration, length, segment speeds, squared goal error')
print(upper_score)
print(f'Same map, upper route: minimum squared obstacle-center distance = {upper_distance}; collision = {upper_distance <= radius_squared}')
print(f'Same map, lower route: minimum squared obstacle-center distance = {lower_distance}; collision = {lower_distance <= radius_squared}')
print(f'Same upper route, reflected obstacle map: minimum squared obstacle-center distance = {other_distance}; collision = {other_distance <= radius_squared}')
print('Conclusion: exact endpoint and travel metrics do not determine collision-free completion.')
