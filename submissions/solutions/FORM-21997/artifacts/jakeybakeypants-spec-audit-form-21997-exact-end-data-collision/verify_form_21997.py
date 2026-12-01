from fractions import Fraction


def moduli_orbit(value):
    x = Fraction(value)
    return frozenset((x, 1 - x, 1 / x, 1 / (1 - x), x / (x - 1), (x - 1) / x))


def partial_end_record(bottom, top):
    # For the quasi-Fuchsian group Q(bottom, top), Bers simultaneous
    # uniformization gives four peripheral parabolics and two
    # geometrically finite ends. The top conformal structure is omitted.
    peripheral_trace_squares = (4, 4, 4, 4)
    simply_degenerate_ends = 0
    return (peripheral_trace_squares, simply_degenerate_ends, moduli_orbit(bottom))


def mismatches(first, second):
    return sum(a != b for a, b in zip(first, second, strict=True))


def main():
    target = (2, 3)
    control = (2, 3)
    counterexample = (2, 4)
    target_record = partial_end_record(*target)
    control_errors = mismatches(target_record, partial_end_record(*control))
    counterexample_errors = mismatches(target_record, partial_end_record(*counterexample))
    orbits = {x: moduli_orbit(x) for x in (2, 3, 4)}
    for x, y in ((2, 3), (2, 4), (3, 4)):
        assert not (orbits[x] & orbits[y])
    assert control_errors == counterexample_errors == 0
    print('Exact partial-record mismatches, positive control:', control_errors)
    print('Exact partial-record mismatches, counterexample:', counterexample_errors)
    for x in (2, 3, 4):
        print(f'Cross-ratio orbit for X_{x}:', ', '.join(map(str, sorted(orbits[x]))))
    print('Top conformal moduli orbit intersection size:', len(orbits[3] & orbits[4]))
    print('Q(2,3) and Q(2,4) have different conformal boundaries, even allowing end exchange.')


if __name__ == '__main__':
    main()
