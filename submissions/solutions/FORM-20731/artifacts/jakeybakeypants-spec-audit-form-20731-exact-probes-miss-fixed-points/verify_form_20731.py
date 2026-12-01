from fractions import Fraction


def translation(x):
    return x + 1


def capped_translation(x, cap):
    return min(x + 1, cap)


def main():
    probes = [Fraction(k, 7) for k in range(-350, 351)]
    cap = max(probes) + 2
    translated = [translation(x) for x in probes]
    capped = [capped_translation(x, cap) for x in probes]
    mismatches = sum(a != b for a, b in zip(translated, capped))
    print(f'Exact probe count: {len(probes)}')
    print(f'Exact output mismatches: {mismatches}')
    print(f'Translation displacement for every real x: 1')
    print(f'Capped map displacement at x={cap}: {capped_translation(cap, cap) - cap}')
    print(f'Translation displacement at x={cap}: {translation(cap) - cap}')
    assert mismatches == 0
    assert capped_translation(cap, cap) == cap
    assert translation(cap) - cap == 1


if __name__ == '__main__':
    main()
