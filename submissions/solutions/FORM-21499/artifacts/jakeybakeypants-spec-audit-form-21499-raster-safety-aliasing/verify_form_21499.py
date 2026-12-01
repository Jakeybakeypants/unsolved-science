from fractions import Fraction

# Coordinates are in quarter-meter units. Robot and obstacle radii
# are each half a unit, so collision occurs at squared distance <= 1.
START = (0, 0)
GOAL = (32, 0)
ROUTES = {
    'upper': (START, (0, 8), (32, 8), GOAL),
    'lower': (START, (0, -8), (32, -8), GOAL),
}
WORLDS = {'upper obstacle': (18, 8), 'lower obstacle': (18, -8)}
RASTER = [(x, y) for x in range(0, 33, 4) for y in range(-8, 9, 4)]


def point_d2(point, center):
    return (point[0] - center[0]) ** 2 + (point[1] - center[1]) ** 2


def swept_d2(a, b, center):
    assert a[0] == b[0] or a[1] == b[1]
    nearest = tuple(max(min(u, v), min(c, max(u, v))) for u, v, c in zip(a, b, center))
    return point_d2(nearest, center)


def edges(route):
    return zip(route, route[1:])


def length_m(route):
    return Fraction(sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in edges(route)), 4)


observations = {world: tuple(point_d2(p, c) <= 1 for p in RASTER) for world, c in WORLDS.items()}
assert len(set(observations.values())) == 1
assert not any(next(iter(observations.values())))
assert all(p in RASTER for route in ROUTES.values() for p in route)
# The corridor graph is the union of these two internally disjoint paths.
# They are its only simple start-to-goal routes.
lengths = {name: length_m(route) for name, route in ROUTES.items()}
assert set(lengths.values()) == {12}
print(f'Identical all-clear observations at {len(RASTER)} raster samples; both graph optima are 12 m.')

safe = {}
for world, center in WORLDS.items():
    for name, route in ROUTES.items():
        d2 = min(swept_d2(a, b, center) for a, b in edges(route))
        safe[world, name] = int(d2 > 1)
        print(f'{world}; {name} route: exact squared swept distance = {d2} (collision threshold = 1), safe = {safe[world, name]}')

assert [safe[w, r] for w in WORLDS for r in ROUTES] == [0, 1, 1, 0]
worst_case_deterministic = max(min(safe[w, r] for w in WORLDS) for r in ROUTES)
# Identical input forces a common route distribution. Any mixture of
# the two routes has the same success averaged over the two worlds.
average_success = {r: Fraction(sum(safe[w, r] for w in WORLDS), len(WORLDS)) for r in ROUTES}
upper_bound = max(average_success.values())
fair_mix = min(Fraction(sum(safe[w, r] for r in ROUTES), len(ROUTES)) for w in WORLDS)
assert worst_case_deterministic == 0 and upper_bound == fair_mix == Fraction(1, 2)
print(f'Best worst-case safe completion: deterministic = {worst_case_deterministic}; randomized = {fair_mix}.')
