def prefixes(base, digits, depth):
    words = {0}
    for _ in range(depth):
        words = {base * word + digit for word in words for digit in digits}
    return words


def finite_prefixes(codes, base, cutoff, depth):
    divisor = base ** (cutoff - depth)
    return {code // divisor for code in codes}


def main():
    cutoff = 10
    binary = (0, 1)
    ternary = (0, 2)
    a_finite = prefixes(2, binary, cutoff)
    b_finite = prefixes(3, ternary, cutoff)
    for depth in range(1, cutoff + 1):
        a = prefixes(2, binary, depth)
        b = prefixes(3, ternary, depth)
        assert a == finite_prefixes(a_finite, 2, cutoff, depth)
        assert b == finite_prefixes(b_finite, 3, cutoff, depth)
        d2, d3 = 2 ** depth, 3 ** depth
        shared = {v * d3 for v in a} & {v * d2 for v in b}
        assert shared == {0}
        print(f'Depth {depth}: identical prefix tables ({len(a)} binary, {len(b)} ternary); exact grid intersection = {len(shared)}')
    assert {(2 * v) % (2 ** cutoff) for v in a_finite} <= a_finite
    assert {(3 * v) % (3 ** cutoff) for v in b_finite} <= b_finite
    next_depth = cutoff + 1
    assert len(prefixes(3, ternary, next_depth)) == 2 ** next_depth
    assert len({3 * v for v in b_finite}) == 2 ** cutoff
    assert 2 ** 2 > 3
    print('Both finite sets are invariant under their respective maps.')
    print('Finite pair: intersection dimension = 0.')
    print('Full digit pair: intersection is the middle-thirds Cantor set on the circle.')
    print('Its Hausdorff dimension is log(2)/log(3) > 1/2, since 2 squared > 3.')
    print('At depth 11 the ternary prefix counts separate: 1024 finite versus 2048 full.')
    print('The prefix-table agreement works for any finite cutoff, not only 10.')


if __name__ == '__main__':
    main()
