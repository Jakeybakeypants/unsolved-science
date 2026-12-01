from fractions import Fraction as F


def norm2_scaled(p):
    x, y = p
    return x*x + 3*y*y


# The triangle coordinates encode actual coordinates (x, sqrt(3) * y).
triangle = [(F(0), F(0)), (F(1), F(0)), (F(1, 2), F(1, 2))]
for i, (x, y) in enumerate(triangle):
    u, v = triangle[(i + 1) % 3]
    assert norm2_scaled((x-u, y-v)) == 1
centroid = tuple(sum(axis)/3 for axis in zip(*triangle))
centered = [(x-centroid[0], y-centroid[1]) for x, y in triangle]
assert tuple(map(sum, zip(*centered))) == (0, 0)
radius2 = F(1, 3)
assert all(norm2_scaled(p) == radius2 for p in centered)
# Zero centered sum cancels cross terms for any proposed disk center.
# Mean squared vertex distance is radius2 plus squared center displacement.
# Planar Jung's theorem gives a matching universal disk.

# These polygon coordinates are ordinary Cartesian coordinates times 1000.
quarter = [(577, 0), (533, 221), (408, 408), (221, 533)]
vertices = []
for _ in range(4):
    vertices.extend(quarter)
    quarter = [(-y, x) for x, y in quarter]
assert all(3*(x*x+y*y) < 1000**2 for x, y in vertices)
# Certify that every nonincident vertex is left of every directed edge.
area2 = 0
for i, (x, y) in enumerate(vertices):
    j = (i + 1) % len(vertices)
    u, v = vertices[j]
    for k, (a, b) in enumerate(vertices):
        if k != i and k != j:
            assert (u-x)*(b-y) - (v-y)*(a-x) > 0
    area2 += x*v - y*u
polygon_area = F(area2, 2*1000**2)
assert polygon_area == F(254813, 250000)
# Each coordinate span is at most the diameter, so the unit square is universal.
square_area = F(1)
assert polygon_area > square_area
print('Exact minimum universal disk radius squared:', radius2)
print('Exact area of an inscribed rational polygon:', polygon_area)
print('Area of the universal unit square:', square_area)
print('Certified positive lower bound on disk area minus square area:', polygon_area-square_area)
