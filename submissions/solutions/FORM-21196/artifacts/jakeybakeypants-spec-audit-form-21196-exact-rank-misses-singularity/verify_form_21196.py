from fractions import Fraction
from itertools import product


def gradient(point, coupled):
    x, y, z, w = point
    if coupled:
        u = z - y * w
        return (y * y, 2 * x * y - 2 * w * u, 2 * u, -2 * y * u)
    return (y * y, 2 * x * y, 2 * z, 0)


def hessian(point, coupled):
    x, y, z, w = point
    if coupled:
        cross = -2 * z + 4 * y * w
        return (
            (0, 2 * y, 0, 0),
            (2 * y, 2 * x + 2 * w * w, -2 * w, cross),
            (0, -2 * w, 2, -2 * y),
            (0, cross, -2 * y, 2 * y * y),
        )
    return (
        (0, 2 * y, 0, 0),
        (2 * y, 2 * x, 0, 0),
        (0, 0, 2, 0),
        (0, 0, 0, 0),
    )


def kernel_direction(point, coupled):
    _, y, z, w = point
    if coupled:
        return (z - y * w, 0, y * y, y)
    return (0, 0, 0, 1)


def dot(left, right):
    return sum(a * b for a, b in zip(left, right))


def principal_minor(matrix, indices):
    (a, b, c), (d, e, f), (g, h, i) = [
        [matrix[row][column] for column in indices] for row in indices
    ]
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def certify_rank_three(point, coupled, indices):
    matrix = hessian(point, coupled)
    direction = kernel_direction(point, coupled)
    assert any(direction)
    assert all(dot(row, direction) == 0 for row in matrix)
    minor = principal_minor(matrix, indices)
    assert minor != 0
    return direction, minor


def main():
    # Express the integer grid in coordinates centered at y = z = 1/2.
    half = Fraction(1, 2)
    points = list(product(range(-1, 2), repeat=4))
    for x, grid_y, grid_z, w in points:
        point = (x, grid_y - half, grid_z - half, w)
        for coupled in (False, True):
            direction, minor = certify_rank_three(point, coupled, (0, 1, 2))
            assert minor == -8 * point[1] ** 2
            for step in (-1, 1):
                displaced = tuple(p + step * v for p, v in zip(point, direction))
                assert gradient(displaced, coupled) == gradient(point, coupled)
    print(f'Both phases: rank 3 at all {len(points)} grid points, with 2 exact fiber displacements per point.')

    origin = (1, 0, 0, 0)
    assert hessian(origin, True) == ((0, 0, 0, 0), (0, 2, 0, 0), (0, 0, 2, 0), (0, 0, 0, 0))
    print('Coupled phase: rank 2 at the common path endpoint.')
    for denominator in (2, 10, 100, 1000, 10000):
        t = Fraction(1, denominator)
        left, left_minor = certify_rank_three((1, 0, t, 0), True, (1, 2, 3))
        right, right_minor = certify_rank_three((1, t, 0, 0), True, (0, 1, 2))
        assert left_minor == right_minor == -8 * t * t
        left_line = tuple(v / t for v in left)
        right_line = tuple(v / t for v in right)
        assert left_line == (1, 0, 0, 0)
        assert right_line == (0, 0, t, 1)
        assert dot(left_line, right_line) == 0
        print(f't={t}: both rank minors={left_minor}, kernel squared overlap=0')
    print('The path formulas give distinct limiting kernel lines e1 and e4 as t tends to zero.')
    print('The uncoupled phase has constant regular kernel e4, which extends across its rank-drop set.')


if __name__ == '__main__':
    main()
