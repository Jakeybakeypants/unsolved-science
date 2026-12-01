from fractions import Fraction as F
from itertools import product
from math import sqrt

CENTER = (960, 600)
CAMERAS = ((640, 40), (1280, 80))


def project(camera, point):
    focal, height = camera
    x, y, z = point
    depth = height - z
    assert depth > 0
    return CENTER[0] + focal * x / depth, CENTER[1] - focal * y / depth


def plane_map(camera):
    focal, height = camera
    scale = F(focal, height)
    return ((scale, 0, CENTER[0]), (0, -scale, CENTER[1]), (0, 0, 1))


def squared_gap(point):
    a, b = (project(camera, point) for camera in CAMERAS)
    return sum((u - v) ** 2 for u, v in zip(a, b))


assert plane_map(CAMERAS[0]) == plane_map(CAMERAS[1])
pitch = list(product((F(21 * i, 4) for i in range(-10, 11)), (F(17 * j, 4) for j in range(-8, 9)), (F(0),)))
plane_max = max(map(squared_gap, pitch))
assert plane_max == 0
crossbar = (F(105, 2), F(183, 50), F(61, 25))
assert squared_gap((crossbar[0], crossbar[1], F(0))) == 0
crossbar_gap = squared_gap(crossbar)
assert crossbar_gap > 28 ** 2
for camera in CAMERAS:
    u, v = project(camera, crossbar)
    assert 0 <= u < 1920 and 0 <= v < 1200
print(f'Entire pitch plane: identical rational homography, scale {plane_map(CAMERAS[0])[0][0]} px/m')
print(f'Exact pitch-grid check: {len(pitch)} points, maximum squared difference {plane_max} px^2')
print(f'Distinct (focal length in px, height in m): {CAMERAS}')
print(f'Crossbar endpoint at 2.44 m: exact squared disagreement {crossbar_gap} px^2')
print(f'Crossbar disagreement: {sqrt(crossbar_gap):.3f} px (strictly above 28 px by exact comparison)')
