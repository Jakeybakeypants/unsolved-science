from fractions import Fraction as F


def resistance(profile, x):
    return sum((max(F(0), min(x, right) - left) / diffusivity
                for left, right, diffusivity in profile), F(0))


def exact_check(profile, inner, outer):
    assert profile[0][0] == 0 and profile[-1][1] == 1
    assert all(a < b and d > 0 for a, b, d in profile)
    assert all(p[1] == q[0] for p, q in zip(profile, profile[1:]))
    total = resistance(profile, F(1))

    def concentration(x):
        return inner + (outer - inner) * resistance(profile, x) / total

    assert concentration(F(0)) == inner and concentration(F(1)) == outer
    fluxes = [-d * (concentration(b) - concentration(a)) / (b - a)
              for a, b, d in profile]
    assert all(j == fluxes[0] for j in fluxes)
    return concentration, fluxes[0], 1 / total


def profile(extent, enhanced):
    return [(F(0), extent, enhanced), (extent, F(1), F(1))]


def extent(layers):
    return max(b for _, b, d in layers if d > 1)


def main():
    a = profile(F(1, 2), F(2))
    b = profile(F(1, 3), F(4))
    ca, ja, ga = exact_check(a, F(0), F(1))
    cb, jb, gb = exact_check(b, F(0), F(1))
    # Equal conductance gives the same flux for every pair of boundary values.
    assert ga == gb == F(4, 3)
    assert ja == jb == -F(4, 3)
    assert extent(a) / extent(b) == F(3, 2)
    x = F(1, 3)
    assert ca(x) == F(2, 9) and cb(x) == F(1, 9)
    print(f'Both exact boundary response maps: J = -{ga} * (C_outer - C_inner)')
    print(f'Unit contrast: J_A = {ja}, J_B = {jb}')
    print(f'Overshoot extents: A = {extent(a)}, B = {extent(b)}, ratio = {extent(a) / extent(b)}')
    print(f'At x = {x}: C_A = {ca(x)}, C_B = {cb(x)}, difference = {ca(x) - cb(x)}')
    print('PASS: identical exact boundary flux does not identify the extent of enhanced mixing.')
    print('This is a specification counterexample, not a test of the pending adapter.')


if __name__ == '__main__':
    main()
