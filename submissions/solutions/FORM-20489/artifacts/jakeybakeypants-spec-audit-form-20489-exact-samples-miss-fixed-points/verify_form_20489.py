from fractions import Fraction
from itertools import combinations


def quasi_ratio(mapping, x, y):
    # For singleton values, Hausdorff and point-to-set distances reduce to abs.
    fx, fy = mapping[x], mapping[y]
    control = max(abs(x - y), abs(x - fx), abs(y - fy),
                  abs(x - fy), abs(y - fx))
    return Fraction(abs(fx - fy), control)


def main():
    # A finite subset of the real line is complete, with closed singleton values.
    sample = range(100)
    space = range(102)
    good = {x: 100 for x in space}
    bad = good.copy()
    bad[100] = 101
    q = Fraction(1, 2)

    assert all(good[x] == bad[x] for x in sample)
    sampled_pairs = list(combinations(sample, 2))
    all_pairs = list(combinations(space, 2))
    sampled_max = max(quasi_ratio(bad, x, y) for x, y in sampled_pairs)
    good_max = max(quasi_ratio(good, x, y) for x, y in all_pairs)
    bad_max = max(quasi_ratio(bad, x, y) for x, y in all_pairs)
    good_fixed = [x for x in space if good[x] == x]
    bad_fixed = [x for x in space if bad[x] == x]

    assert sampled_max == good_max == 0
    assert sampled_max <= q < bad_max == quasi_ratio(bad, 100, 101) == 1
    assert good_fixed == [100] and bad_fixed == []
    print(f'Sampled pairs: {len(sampled_pairs)} of {len(all_pairs)}')
    print(f'Exact sampled maximum for both maps: {sampled_max}; threshold: {q}')
    print(f'Global maximum and fixed points for the constant map: {good_max}, {good_fixed}')
    print(f'Global maximum and fixed points for the modified map: {bad_max}, {bad_fixed}')
    print('The omitted pair (100, 101) forms a 2-cycle and requires q >= 1.')


if __name__ == '__main__':
    main()
