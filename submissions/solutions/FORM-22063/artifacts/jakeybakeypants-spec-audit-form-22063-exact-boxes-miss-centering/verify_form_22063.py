from itertools import product
from math import isqrt


def area(box):
    left, right, down, up = box
    return (left + right) * (down + up)


def exact_midpoint_box(a, b):
    # Extents are ordered left, right, down, up. The four coordinate
    # directions bound the Wulff intersection by this candidate box.
    c = tuple(isqrt(x * y) for x, y in zip(a, b))
    assert all(z * z == x * y for x, y, z in zip(a, b, c))

    # In each quadrant, write X = abs(u_x), Y = abs(u_y).
    # h_a(u) h_b(u) - h_c(u)^2 has zero X^2 and Y^2 terms.
    # Its XY coefficient is checked exactly below. This proves the
    # reverse inclusion for all directions, not just a direction grid.
    for i, j in product((0, 1), (2, 3)):
        assert a[i] * b[i] + a[j] * b[j] >= 2 * c[i] * c[j]
    return c


def squared_volumes(a, b):
    return area(exact_midpoint_box(a, b)) ** 2, area(a) * area(b)


def main():
    boxes = [(x, x, y, y) for x, y in product((1, 4, 9), repeat=2)]
    scores = [squared_volumes(a, b) for a, b in product(boxes, repeat=2)]
    assert all(lhs == rhs for lhs, rhs in scores)
    print(f'Origin-symmetric positive controls: {len(scores)} of {len(scores)} exact equalities')

    a = (1, 9, 1, 1)
    b = (9, 1, 1, 1)
    c = exact_midpoint_box(a, b)
    lhs, rhs = squared_volumes(a, b)
    assert c == (3, 3, 1, 1)
    assert (lhs, rhs) == (144, 400)
    print(f'Distinct centers: input areas {area(a)} and {area(b)}, midpoint area {area(c)}')
    print(f'Exact rejection of broader claim: {lhs} < {rhs} in the squared inequality; area ratio 3/5')

    centered = (5, 5, 1, 1)
    assert squared_volumes(centered, centered) == (400, 400)
    print('After translating each input to the origin: midpoint area 20; exact equality')


if __name__ == '__main__':
    main()
