from fractions import Fraction as F

LOW, HIGH = F(1, 4), F(3, 4)


def clip_at_seam(polygon, sign):
    result = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if sign * a[0] >= 0:
            result.append(a)
        if a[0] * b[0] < 0:
            fraction = a[0] / (a[0] - b[0])
            result.append((F(0), a[1] + fraction * (b[1] - a[1])))
    return result


def area(polygon):
    edges = zip(polygon, polygon[1:] + polygon[:1])
    return abs(sum((a[0] * b[1] - a[1] * b[0] for a, b in edges), F(0))) / 2


def strip_point(u, r, length, time):
    s = u + (length + 4) * time - length - 2 + (1 - 2 * time) * (r - F(1, 2))
    return s, r


def place(s, r, horizontal):
    if horizontal:
        return 1 - r + s, r
    return 1 - r, r + s


def squared_distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


print('For every time in [0,1], the strip map is a shear plus translation with determinant 1.')
print('Both corridor maps have determinant 1 and agree at s=0. Their inverse recovers s=x+y-1 and r=y or r=1-x according to the sign of s.')
print('For s<=0 the image stays in x<=1, 0<=y<=1. For s>=0 it stays in 0<=x<=1, y>=0. These inequalities hold over the entire motion.')
for length in (6, 60, 600):
    material = [(0, LOW), (length, LOW), (length, HIGH), (0, HIGH)]
    for step in range(17):
        time = F(step, 16)
        strip = [strip_point(u, r, length, time) for u, r in material]
        horizontal = [place(s, r, True) for s, r in clip_at_seam(strip, -1)]
        vertical = [place(s, r, False) for s, r in clip_at_seam(strip, 1)]
        assert all(x <= 1 and 0 <= y <= 1 for x, y in horizontal)
        assert all(0 <= x <= 1 and y >= 0 for x, y in vertical)
        assert area(horizontal) + area(vertical) == F(length, 2)
        if step == 0:
            assert not vertical and all(x < 0 for x, y in horizontal)
            assert len({x for x, y in horizontal}) == 2
        if step == 16:
            assert not horizontal and all(y > 1 for x, y in vertical)
            assert len({y for x, y in vertical}) == 2
    midpoint = [strip_point(u, F(1, 2), length, F(1, 2)) for u in (0, length)]
    middle_distance = squared_distance(place(*midpoint[0], True), place(*midpoint[1], False))
    assert middle_distance == F(length ** 2, 2)
    print(f'Length {length}, width 1/2, exact area {F(length, 2)}. Squared distance between two material points falls from {length ** 2} to {middle_distance}.')
print('The construction works for every positive integer length, so the area under the deformable interpretation is unbounded.')
