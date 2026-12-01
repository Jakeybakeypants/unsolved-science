from fractions import Fraction


def wrapping_rows(L):
    return [[(x, y) for x in range(L)] for y in range(L)]


def contractible_rectangles(L):
    half = L // 2
    return [
        [(x, y) for x in range(a, a + half)]
        + [(x, y + 1) for x in range(a + half - 1, a - 1, -1)]
        for y in range(0, L, 2) for a in (0, half)
    ]


def signed_step(a, b, L):
    return (b - a + 1) % L - 1


def check_cycles(cycles, L):
    assert len(cycles) == L and all(len(c) == L for c in cycles)
    sites = [site for cycle in cycles for site in cycle]
    assert len(sites) == L * L
    assert set(sites) == {(x, y) for x in range(L) for y in range(L)}
    winds = []
    for cycle in cycles:
        total_x = 0
        for (x, y), (u, v) in zip(cycle, cycle[1:] + cycle[:1]):
            dx = signed_step(x, u, L)
            dy = signed_step(y, v, L)
            assert abs(dx) + abs(dy) == 1
            total_x += dx
        wind, remainder = divmod(total_x, L)
        assert remainder == 0
        winds.append(wind)
    return winds


def main():
    print('Ideal bosons, unit hopping, unit filling, square torus')
    for L in (4, 8, 16, 32, 64):
        a = check_cycles(wrapping_rows(L), L)
        b = check_cycles(contractible_rectangles(L), L)
        assert a == [1] * L and b == [0] * L
        # Matching cycle and site indices permutes the zero-twist hopping matrices.
        # This permutation also identifies their fixed-particle-number spectra.
        # A total x twist theta gives cycle holonomy exp(i * w * theta).
        # Fourier diagonalization gives the lowest branch -2*cos(w*theta/L)
        # near zero twist. Every boson can occupy that branch.
        N = L * L
        e0 = -2 * N
        stiffness_a = Fraction(2 * N * a[0] ** 2, L * L)
        stiffness_b = Fraction(2 * N * b[0] ** 2, L * L)
        assert stiffness_a == 2 and stiffness_b == 0
        print(f'L={L}: identical entire untwisted spectra, common E0={e0}; '
              f'x-twist stiffness={stiffness_a} (rows) vs {stiffness_b} (rectangles)')
    print('The exact stiffness difference is size-independent; the same construction works for every even L >= 4.')


if __name__ == '__main__':
    main()
