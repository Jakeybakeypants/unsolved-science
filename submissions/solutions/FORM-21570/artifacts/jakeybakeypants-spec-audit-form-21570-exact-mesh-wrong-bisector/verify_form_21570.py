from fractions import Fraction as Q


def mesh(bottom_x, top_x):
    return (
        ((0, 0), (bottom_x, 0), (top_x, 1), (0, 1)),
        ((bottom_x, 0), (1, 0), (1, 1), (top_x, 1)),
    )


def edges(polygon):
    return zip(polygon, polygon[1:] + polygon[:1])


def cross(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def area(polygon):
    return Q(sum(cross((0, 0), a, b) for a, b in edges(polygon))) / 2


def squared_distance(p, site):
    return sum((x - s) ** 2 for x, s in zip(p, site))


def check_partition(cells, sites):
    left, right = cells
    bottom_x, top_x = left[1][0], left[2][0]
    # A shared affine cut strictly inside the square gives full coverage and disjoint interiors.
    assert 0 < bottom_x < 1 and 0 < top_x < 1
    assert cells == mesh(bottom_x, top_x)
    shared = set(edges(left)) & {(b, a) for a, b in edges(right)}
    assert len(shared) == 1
    for polygon, site in zip(cells, sites):
        assert area(polygon) == Q(1, 2)
        assert all(cross(a, b, site) > 0 for a, b in edges(polygon))
    return len(shared)


def max_assignment_gap(cells, sites):
    # The squared-distance difference is affine, so a convex cell attains its maximum at a vertex.
    return max(
        squared_distance(p, sites[i]) - squared_distance(p, sites[1 - i])
        for i, polygon in enumerate(cells)
        for p in polygon
    )


def main():
    half = Q(1, 2)
    sites = ((Q(1, 4), half), (Q(3, 4), half))
    correct = mesh(half, half)
    incorrect = mesh(Q(1, 4), Q(3, 4))
    for name, cells in (('Voronoi', correct), ('Slanted', incorrect)):
        shared = check_partition(cells, sites)
        print(f'{name}: exact unit-square partition, cell areas 1/2 and 1/2, {shared} shared edge, both generators strictly inside their assigned cells')
    correct_gap = max_assignment_gap(correct, sites)
    incorrect_gap = max_assignment_gap(incorrect, sites)
    assert correct_gap == 0 and incorrect_gap == Q(1, 4)
    witness = (Q(5, 8), Q(7, 8))
    assert all(cross(a, b, witness) > 0 for a, b in edges(incorrect[0]))
    witness_gap = squared_distance(witness, sites[0]) - squared_distance(witness, sites[1])
    assert witness_gap == Q(1, 8)
    bottom_x, top_x = incorrect[0][1][0], incorrect[0][2][0]
    crossing_y = (half - bottom_x) / (top_x - bottom_x)
    misassigned_area = (crossing_y * (half - bottom_x) + (1 - crossing_y) * (top_x - half)) / 2
    assert misassigned_area == Q(1, 8)
    print(f'Maximum assigned-minus-nearest squared-distance gap: Voronoi {correct_gap}, slanted {incorrect_gap}')
    print(f'Strict interior witness (5/8, 7/8): squared-distance gap {witness_gap}')
    print(f'Total area assigned to the wrong generator: {misassigned_area} of the unit square')


if __name__ == '__main__':
    main()
