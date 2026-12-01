from itertools import combinations


def squared_distances(points):
    return tuple(
        sum((x - y) ** 2 for x, y in zip(points[i], points[j]))
        for i, j in combinations(range(len(points)), 2)
    )


def orientation(points):
    a, b, c = (tuple(x - y for x, y in zip(point, points[3]))
               for point in points[:3])
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )


def main():
    # Coordinates are ordered by four distinct ligand identities.
    original = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, -1, -1))
    mirror = tuple((-x, y, z) for x, y, z in original)
    pair = (original, mirror)
    descriptors = tuple(squared_distances(points) for points in pair)
    determinants = tuple(orientation(points) for points in pair)
    assert descriptors[0] == descriptors[1] == (2, 2, 6, 2, 6, 6)
    assert determinants == (4, -4)

    # The synthetic target is the exact orientation bit.
    labels = tuple(int(value > 0) for value in determinants)
    retained = {}
    for descriptor, label in zip(descriptors, labels):
        retained.setdefault(descriptor, label)

    # Check both outputs any deterministic binary classifier can give here.
    for prediction in (0, 1):
        errors = sum(prediction != label for label in labels)
        assert errors == 1
        print(f'Predict {prediction} for the shared descriptor: {errors}/2 full-set errors')

    retained_errors = sum(retained[key] != label for key, label in retained.items())
    full_errors = sum(retained[key] != label for key, label in zip(descriptors, labels))
    assert len(retained) == 1 and retained_errors == 0 and full_errors == 1
    print(f'Identical exact squared distances: {descriptors[0]}')
    print(f'Opposite exact orientation determinants: {determinants}')
    print(f'Descriptor-deduplicated score: {retained_errors}/1 errors')
    print(f'Same predictions on both stereoisomers: {full_errors}/2 errors')


if __name__ == '__main__':
    main()
