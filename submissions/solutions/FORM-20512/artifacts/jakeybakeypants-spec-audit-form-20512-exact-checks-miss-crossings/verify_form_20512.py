from itertools import combinations, product


def lattice_points(lower, upper):
    return set(product(*(range(a, b + 1) for a, b in zip(lower, upper))))


def segment_points(start, end):
    assert sum(a != b for a, b in zip(start, end)) == 1
    lower = tuple(min(a, b) for a, b in zip(start, end))
    upper = tuple(max(a, b) for a, b in zip(start, end))
    return lattice_points(lower, upper)


def shift_z(point, offset):
    x, y, z = point
    return x, y, z + offset


def audit(offset):
    bounds = [
        ((-6, -1, -1), (-4, 1, 1)),
        ((3, -1, 4), (5, 1, 6)),
        ((-1, -6, -1), (1, -4, 1)),
        ((-1, 3, 4), (1, 5, 6)),
    ]
    boxes = [lattice_points(shift_z(lo, offset if i >= 2 else 0),
                            shift_z(hi, offset if i >= 2 else 0))
             for i, (lo, hi) in enumerate(bounds)]
    assert all(not (a & b) for a, b in combinations(boxes, 2))
    routes = [
        ((-4, 0, 0), (4, 0, 0), (4, 0, 4)),
        tuple(shift_z(point, offset) for point in ((0, -4, 0), (0, 4, 0), (0, 4, 4))),
    ]
    lengths = []
    edge_points = []
    for edge, (start, bend, end) in enumerate(routes):
        first = segment_points(start, bend)
        second = segment_points(bend, end)
        assert first & second == {bend}
        points = first | second
        expected = {2 * edge: {start}, 2 * edge + 1: {end}}
        assert all(points & box == expected.get(i, set()) for i, box in enumerate(boxes))
        lengths.append(len(points) - 1)
        edge_points.append(points)
    # For axis-aligned segments and boxes with integer coordinates, every
    # nonempty intersection contains an integer point.
    return lengths, edge_points[0] & edge_points[1]


good_lengths, good_crossings = audit(8)
bad_lengths, bad_crossings = audit(0)
assert good_lengths == bad_lengths == [12, 12]
assert good_crossings == set()
assert bad_crossings == {(0, 0, 0)}
print('Both drawings: 4 disjoint boxes, 2 edges, 1 bend per edge, route lengths [12, 12]')
print('Both drawings pass exact endpoint and edge-box checks')
print(f'Valid drawing: {len(good_crossings)} edge-edge intersections')
print(f'Invalid drawing: {len(bad_crossings)} edge-edge intersection at {sorted(bad_crossings)[0]}')
