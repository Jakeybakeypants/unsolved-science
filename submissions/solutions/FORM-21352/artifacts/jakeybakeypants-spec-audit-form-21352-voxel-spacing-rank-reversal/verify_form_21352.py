from math import isqrt


def box(dx=0, dz=0):
    return {(x + dx, y, z + dz) for x in range(6) for y in range(6) for z in range(6)}


def surface(mask):
    steps = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    return {(x, y, z) for x, y, z in mask if any(
        (x + a, y + b, z + c) not in mask for a, b, c in steps
    )}


def directed_hd95_squared(source, target, spacing):
    sx, sy, sz = spacing
    distances = sorted(min(
        ((x - a) * sx) ** 2 + ((y - b) * sy) ** 2 + ((z - c) * sz) ** 2
        for a, b, c in target
    ) for x, y, z in source)
    rank = (95 * len(distances) + 99) // 100
    return distances[rank - 1]


def hd95_squared(a, b, spacing):
    return max(directed_hd95_squared(a, b, spacing), directed_hd95_squared(b, a, spacing))


reference = surface(box())
a = surface(box(dx=2))
b = surface(box(dz=1))
index_scores = tuple(hd95_squared(reference, p, (1, 1, 1)) for p in (a, b))
physical_scores = tuple(hd95_squared(reference, p, (1, 1, 5)) for p in (a, b))
assert index_scores == (4, 1), index_scores
assert physical_scores == (4, 25), physical_scores
assert index_scores[1] < index_scores[0] and physical_scores[0] < physical_scores[1]
print('Voxel-index HD95: A = {}, B = {}; B ranks first'.format(*map(isqrt, index_scores)))
print('Physical HD95 at 1 x 1 x 5 mm spacing: A = {} mm, B = {} mm; A ranks first'.format(*map(isqrt, physical_scores)))
print('The ranking reverses on identical masks with exact integer arithmetic.')
