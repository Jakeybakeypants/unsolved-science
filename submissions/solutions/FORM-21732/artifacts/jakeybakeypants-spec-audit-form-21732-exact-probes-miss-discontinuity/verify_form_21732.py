from fractions import Fraction


def demonstrate(grid_size):
    probes = [Fraction(i, grid_size) for i in range(grid_size + 1)]
    exceptional_point = Fraction(1, 2 * grid_size)
    zero = Fraction(0)
    one = Fraction(1)

    def good(x):
        return (zero, one) if x == exceptional_point else (zero,)

    def bad(x):
        return (one,) if x == exceptional_point else (zero,)

    mismatches = sum(good(x) != bad(x) for x in probes)
    assert mismatches == 0
    assert exceptional_point not in probes

    # At the exceptional point, this open interval contains the bad fiber.
    lower, upper = Fraction(3, 4), Fraction(5, 4)
    assert all(lower < y < upper for y in bad(exceptional_point))
    # For every positive n, the witness lies in [0, 1]. Its distance
    # to the exceptional point is exceptional_point / n, which tends to zero.
    for n in (1, 10, 100, 1000):
        distance = exceptional_point / n
        witness = exceptional_point + distance
        assert exceptional_point < witness <= 1
        assert bad(witness) == (zero,)
        assert not any(lower < y < upper for y in bad(witness))

    # The good map is upper semicontinuous: away from the exceptional
    # point it is locally constant, and at that point every fiber is
    # contained in the exceptional fiber.
    assert set(good(zero)) <= set(good(exceptional_point))
    gap = min(abs(y - z) for y in bad(exceptional_point) for z in bad(witness))
    assert gap == 1
    print(f'{len(probes)} exact probes: {mismatches} mismatches')
    print(f'Exceptional point: {exceptional_point}; witness distance: {distance}; fiber gap: {gap}')


if __name__ == '__main__':
    for grid_size in (16, 256, 4096):
        demonstrate(grid_size)
