from math import prod


def main():
    claimed_degree = 4
    harnack_count = (claimed_degree - 1) * (claimed_degree - 2) // 2 + 1
    radii = (1, 2, 3, 4)

    # The circles x^2 + y^2 = r^2 are smooth projective ovals.
    # Their radii certify strict nesting, and their count matches Harnack's bound.
    assert radii[0] > 0
    assert all(inner < outer for inner, outer in zip(radii, radii[1:]))
    assert len(radii) == harnack_count

    # Compute the distinct roots on y = 0 using exact integer arithmetic.
    roots = sorted({sign * radius for radius in radii for sign in (-1, 1)})
    assert all(prod(x * x - radius * radius for radius in radii) == 0 for x in roots)
    assert len(roots) == 2 * len(radii)

    # For any realization of this nesting type, a projective line through
    # the innermost disk has points inside and outside each disk. Each
    # boundary contributes at least two distinct intersections on the line.
    minimum_intersections = 2 * len(radii)
    assert minimum_intersections > claimed_degree

    print(f'Degree {claimed_degree}: Harnack count = {harnack_count}')
    print(f'Exact witness: {len(radii)} strictly nested smooth ovals')
    print(f'Distinct intersections on y = 0: {roots}')
    print(f'Any realization of this nesting forces at least {minimum_intersections} line intersections')
    print(f'Bezout bound for a nonsingular quartic: {claimed_degree}. Realization is impossible.')


if __name__ == '__main__':
    main()
