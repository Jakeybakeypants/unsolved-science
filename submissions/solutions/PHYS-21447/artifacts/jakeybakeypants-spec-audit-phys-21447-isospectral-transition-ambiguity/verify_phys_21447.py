from fractions import Fraction


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def matvec(h, v):
    return tuple(dot(row, v) for row in h)


def charpoly(h):
    (a, b), (c, d) = h
    return (1, -(a + d), a * d - b * c)


def strength(v, probe):
    return Fraction(dot(v, probe) ** 2, dot(v, v))


def run():
    # Two configurations with the same nuclear spin and parity.
    # The probe vector gives fixed transition amplitudes from a common initial state.
    probe = (1, 1)
    results = []
    for sign in (1, -1):
        h = ((17, -12 * sign), (-12 * sign, 10))
        low = (3, 4 * sign)
        high = (4, -3 * sign)
        assert dot(low, high) == 0
        assert matvec(h, low) == low
        assert matvec(h, high) == tuple(26 * x for x in high)
        poly = charpoly(h)
        assert poly == (1, -27, 26)
        populations = tuple(Fraction(x * x, dot(low, low)) for x in low)
        strengths = (strength(low, probe), strength(high, probe))
        assert sum(strengths) == dot(probe, probe)
        results.append((poly, populations, strengths))
        print(f'Mixing sign {sign:+d}: polynomial {poly}, energies (1, 26)')
        print('  Lower-state configuration probabilities:', *populations)
        print('  Lower and upper transition strengths:', *strengths)
        print('  Total transition strength:', sum(strengths))
    assert results[0][:2] == results[1][:2]
    low_a = results[0][2][0]
    low_b = results[1][2][0]
    assert (low_a, low_b) == (Fraction(49, 25), Fraction(1, 25))
    print('Exact ratio of lower-line strengths:', low_a / low_b)


if __name__ == '__main__':
    run()
