from fractions import Fraction as Q


def distance(x, y):
    return y - x if x <= y else 2 * (x - y)


def audit(probes):
    half = Q(1, 2)
    boundary = max(probes)
    fixed = boundary + 1

    def genuine(x):
        return (x + fixed) / 2

    def impostor(x):
        return genuine(x) if x <= boundary else x + half

    good = [genuine(x) for x in probes]
    bad = [impostor(x) for x in probes]
    assert good == bad
    ratios = [
        distance(bad[i], bad[j]) / distance(x, y)
        for i, x in enumerate(probes)
        for j, y in enumerate(probes)
        if i != j
    ]
    assert min(ratios) == max(ratios) == half

    # The affine pieces agree at the boundary. The displacement on
    # the left is decreasing, so its minimum is at the boundary.
    assert genuine(boundary) == boundary + half
    assert genuine(fixed) == fixed
    assert genuine(boundary) - boundary == half
    # The right piece has constant displacement and preserves distance.
    u, v = boundary + 1, boundary + 2
    assert impostor(u) - u == impostor(v) - v == half
    outside = distance(impostor(u), impostor(v)) / distance(u, v)
    assert outside == 1

    print(f'{len(probes)} inputs, {len(ratios)} ordered pairs')
    print(f'Identical exact outputs; every observed distance ratio: {half}')
    print(f'Unobserved ordered pair ({u}, {v}): impostor ratio {outside}')
    print(f'Genuine fixed point: {fixed}; impostor global displacement lower bound: {half}')


if __name__ == '__main__':
    audit([Q(k, 8) for k in range(-64, 65)])
