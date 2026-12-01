def in_class_union(a, modulus, omit_zero):
    return a > 0 and a % 2 == 0 and (not omit_zero or a % modulus != 0)


def represented(n, modulus, omit_zero):
    assert n >= 8 and modulus > 2 and modulus % 2 == 0
    if n % 2 == 0:
        # The only even prime is 2, so this test is necessary and sufficient.
        return in_class_union(n - 2, modulus, omit_zero)
    # Both differences are positive even integers and differ by 2.
    # At most one is divisible by modulus, so 3 and 5 suffice for every odd n.
    return any(in_class_union(n - p, modulus, omit_zero) for p in (3, 5))


def main():
    start, cutoff, modulus = 8, 100000, 2**17
    prefix = range(start, cutoff + 1)
    scores = [sum(represented(n, modulus, omit) for n in prefix)
              for omit in (False, True)]
    assert scores == [len(prefix), len(prefix)]
    window = range(start, start + 3 * modulus)
    full_holes = [n for n in window if not represented(n, modulus, False)]
    reduced_holes = [n for n in window if not represented(n, modulus, True)]
    assert full_holes == []
    assert reduced_holes == [k * modulus + 2 for k in (1, 2, 3)]
    print(f'Exact prefix coverage: both candidates score {scores[0]}/{len(prefix)}')
    print(f'Over three periods: full union misses {len(full_holes)}; reduced union misses {reduced_holes}')
    print(f'For n >= {start}, reduced-union misses are exactly n congruent to 2 modulo {modulus}, hence infinite')


if __name__ == '__main__':
    main()
