from fractions import Fraction as F


def norm_squared(v):
    return sum(x * x for x in v)


def hull_inradius_squared(v, w):
    # For a nondegenerate hull of ±v and ±w, these two edges
    # and their opposites bound the hull. The origin is its center.
    det = v[0] * w[1] - v[1] * w[0]
    assert det != 0
    return min(
        det * det / norm_squared(tuple(a + sign * b for a, b in zip(v, w)))
        for sign in (-1, 1)
    )


def axis_support(v, w):
    return tuple(max(abs(a), abs(b)) for a, b in zip(v, w))


def main():
    # Synthetic two-charge spectra in an isotropic normalization
    # where the extremality region is the unit disk.
    v = (F(3, 2), F(0))
    good = (F(0), F(3, 2))
    bad = (F(9, 10), F(6, 5))
    radii = []
    for label, w in [('orthogonal', good), ('skewed', bad)]:
        norms = (norm_squared(v), norm_squared(w))
        support = axis_support(v, w)
        radius_squared = hull_inradius_squared(v, w)
        assert norms == (F(9, 4), F(9, 4))
        assert min(support) > 1
        radii.append(radius_squared)
        print(f'{label}: squared norms {norms[0]}, {norms[1]}; axis support {support[0]}, {support[1]}')
        print(f'{label}: squared hull inradius {radius_squared}; contains unit disk: {radius_squared >= 1}')
    assert radii == [F(9, 8), F(9, 20)]
    assert radii[0] >= 1 > radii[1]
    print('Both spectra clear the exact state-norm and axis checks. Only the orthogonal spectrum covers every charge direction.')


if __name__ == '__main__':
    main()
