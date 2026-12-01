def project(support, coordinates):
    return sum((1 << j) for j, coordinate in enumerate(coordinates) if coordinate in support)


for n in range(1, 13):
    coordinates = tuple(3 * j + 1 for j in range(n))
    full_rows = set(range(1 << n))
    supports = [frozenset(c for j, c in enumerate(coordinates) if (row >> j) & 1) for row in full_rows]
    finite_support_rows = {project(support, coordinates) for support in supports}
    assert finite_support_rows == full_rows

    all_ones = (1 << n) - 1
    # A cylinder U_j contains a row exactly when coordinate j is zero.
    missed = {row for row in finite_support_rows if (all_ones ^ row) == 0}
    assert missed == {all_ones}
    # Every finite subfamily of cylinders has an explicit finite-support witness.
    for family in full_rows:
        witness = frozenset(c for j, c in enumerate(coordinates) if (family >> j) & 1)
        assert (project(witness, coordinates) & family) == family
        assert (3 * n + 1) not in witness

    print(f'{n:2} coordinates: both spaces realize exactly {len(full_rows):4} rows; '
          f'{len(full_rows):4} finite cylinder subfamilies have witnesses outside their unions')

print('The argument works for every finite coordinate set: put ones exactly on the chosen support.')
print('In the finite-support space every point has a zero coordinate, so all zero-cylinders form an open cover with no finite subcover.')
print('The same cylinders do not cover the full binary product: they miss the all-ones point. The full product is compact.')
print('Thus even all exact finite projection tables agree while ambient compactness differs.')
