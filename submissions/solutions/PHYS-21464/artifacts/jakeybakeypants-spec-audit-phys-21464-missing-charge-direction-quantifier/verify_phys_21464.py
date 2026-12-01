from fractions import Fraction as F


def support(spectrum, direction):
    x, y = direction
    return max(qx * x + qy * y for qx, qy in spectrum)


def main():
    radius = F(6, 5)
    axes_only = ((radius, 0), (-radius, 0), (0, radius), (0, -radius))
    with_corners = axes_only + tuple((x, y) for x in (-1, 1) for y in (-1, 1))
    axis_scores = tuple(support(axes_only, axis) for axis in axes_only_directions())
    assert axis_scores == tuple(support(with_corners, axis) for axis in axes_only_directions())
    assert axis_scores == (radius,) * 4

    direction = (F(3, 5), F(4, 5))
    assert sum(component ** 2 for component in direction) == 1
    failed_score = support(axes_only, direction)
    passing_score = support(with_corners, direction)
    assert failed_score == F(24, 25) < 1 < passing_score == F(7, 5)

    # These four points are the corners of [-1, 1] squared.
    # Their convex hull contains the unit disk since each unit-disk coordinate has magnitude at most 1.
    assert set(with_corners) - set(axes_only) == {(-1, -1), (-1, 1), (1, -1), (1, 1)}
    print('Both spectra have support 6/5 along all four signed coordinate axes.')
    print(f'Unit direction (3/5, 4/5): axis-only support {failed_score}, shortfall {1 - failed_score}.')
    print(f'At the same direction the spectrum with corners has support {passing_score}.')
    print('The corner spectrum covers the entire unit disk. The axis-only spectrum fails containment.')


def axes_only_directions():
    return ((1, 0), (-1, 0), (0, 1), (0, -1))


if __name__ == '__main__':
    main()
