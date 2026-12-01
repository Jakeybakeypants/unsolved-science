from itertools import product


def preimage_mask(mapping, open_mask):
    return sum(1 << x for x, y in enumerate(mapping) if open_mask & (1 << y))


def failed_preimages(mapping, source_topology, target_topology):
    preimages = {preimage_mask(mapping, mask) for mask in target_topology}
    return preimages - source_topology


def main():
    points = (0, 1)
    discrete = frozenset({0, 1, 2, 3})
    indiscrete = frozenset({0, 3})
    maps = tuple(product(points, repeat=len(points)))
    target = discrete
    identity = points

    counts = []
    failures = []
    for label, source in (('discrete', discrete), ('indiscrete', indiscrete)):
        count = sum(not failed_preimages(mapping, source, target) for mapping in maps)
        missing = failed_preimages(identity, source, target)
        counts.append(count)
        failures.append(missing)
        print(f'{label} source, discrete target: {count}/{len(maps)} maps continuous')
        print(f'  Same identity table {identity}: continuous={not missing}; non-open preimage masks={sorted(missing)}')

    assert counts == [4, 2]
    assert failures == [set(), {1, 2}]
    print('The point sets, target topology, and exact map tables agree; only the source topology changes.')


if __name__ == '__main__':
    main()
