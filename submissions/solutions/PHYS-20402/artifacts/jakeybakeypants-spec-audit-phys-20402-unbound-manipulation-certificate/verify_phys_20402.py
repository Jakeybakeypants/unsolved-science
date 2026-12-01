from itertools import pairwise

START = (-4, 0)
GOAL = (4, 0)
# The carried object and obstacle each have radius 1.
MIN_SEPARATION_SQUARED = (1 + 1) ** 2


def segment_clearance_squared(start, end):
    """Return the exact minimum squared distance to the origin."""
    x0, y0 = start
    x1, y1 = end
    assert x0 == x1 or y0 == y1
    nearest_x = max(min(x0, x1), min(0, max(x0, x1)))
    nearest_y = max(min(y0, y1), min(0, max(y0, y1)))
    return nearest_x ** 2 + nearest_y ** 2


def measure(path):
    assert path[0] == START
    endpoint_error_squared = sum((a - b) ** 2 for a, b in zip(path[-1], GOAL))
    segments = tuple(pairwise(path))
    clearance_squared = min(segment_clearance_squared(a, b) for a, b in segments)
    length = sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in segments)
    return endpoint_error_squared, clearance_squared, length


def main():
    direct = measure((START, GOAL))
    detour = measure((START, (-4, 3), (4, 3), GOAL))
    assert direct == (0, 0, 8)
    assert detour == (0, 9, 14)
    assert direct[1] < MIN_SEPARATION_SQUARED < detour[1]
    print(f'Collision-free motion requires squared center separation > {MIN_SEPARATION_SQUARED}')
    for label, (error, clearance, length) in [('Direct', direct), ('Detour', detour)]:
        print(f'{label}: endpoint error squared = {error}, minimum separation squared = {clearance}, '
              f'path length = {length}, collision-free = {clearance > MIN_SEPARATION_SQUARED}')
    print('The exact endpoint certificate is identical for both paths, even though the direct path crosses the obstacle.')


if __name__ == '__main__':
    main()
