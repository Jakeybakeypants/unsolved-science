from fractions import Fraction


def cantor_contains(value):
    if not 0 <= value <= 1:
        return False
    seen = set()
    while value not in seen:
        if value == 0 or value == 1:
            return True
        seen.add(value)
        scaled = 3 * value
        if scaled <= 1:
            value = scaled
        elif scaled >= 2:
            value = scaled - 2
        else:
            return False
    return True


def sampled_space_contains(x, cells):
    if not 0 <= x <= 1:
        return False
    position = cells * x
    if position >= cells - Fraction(1, 4):
        return cantor_contains(4 * (cells - position))
    index = position.numerator // position.denominator
    return cantor_contains(4 * (position - index))


def main():
    # Build a compact space from disjoint scaled copies of the Cantor set.
    # Each dyadic cell contains a copy starting at its left endpoint.
    # A final reflected copy contains the right endpoint of the unit interval.
    depth = 10
    cells = 2 ** depth
    point_checks = 0
    cell_checks = 0
    for level in range(depth + 1):
        denominator = 2 ** level
        grid = [Fraction(i, denominator) for i in range(denominator + 1)]
        interval_signature = [0 <= x <= 1 for x in grid]
        cantor_signature = [sampled_space_contains(x, cells) for x in grid]
        assert interval_signature == cantor_signature
        point_checks += len(grid)
        # Each cell is occupied in both spaces, as its left endpoint belongs.
        assert all(cantor_signature[:-1])
        cell_checks += denominator

    missing = [Fraction(2 * i + 1, 2 * cells) for i in range(cells)]
    assert all(0 < x < 1 for x in missing)
    assert all(not sampled_space_contains(x, cells) for x in missing)

    # The containing intervals of the copies have positive gaps.
    width = Fraction(1, 4 * cells)
    starts = [Fraction(i, cells) for i in range(cells)] + [1 - width]
    gaps = [right - left - width for left, right in zip(starts, starts[1:])]
    assert min(gaps) == Fraction(1, 2 * cells)

    # Each copy is clopen in the union. Its depth-k Cantor cylinders are
    # clopen and have diameter width / 3**k. These disjoint partitions
    # refine any finite open cover once their diameters fall below its
    # Lebesgue number, proving covering dimension zero. The unit interval
    # has covering dimension one. In particular, the two proper relative
    # opens [0, 2/3) and (1/3, 1] cover it and admit no disjoint open
    # refinement, because the interval is connected.
    print(f'Exactly matching dyadic point checks: {point_checks}')
    print(f'Exactly matching dyadic cell occupancies: {cell_checks}')
    print(f'Finest-cell midpoints present only in the interval: {len(missing)}')
    print(f'Disjoint Cantor copies: {len(starts)}; minimum gap: {min(gaps)}')
    print('Covering dimensions: Cantor union = 0; unit interval = 1')


if __name__ == '__main__':
    main()
