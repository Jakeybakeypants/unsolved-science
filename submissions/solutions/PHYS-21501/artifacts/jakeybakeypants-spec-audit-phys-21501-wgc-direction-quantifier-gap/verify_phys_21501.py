from fractions import Fraction as Q


def support(spectrum, direction):
    return max(sum(x * y for x, y in zip(z, direction)) for z in spectrum)


def main():
    a = Q(5, 4)
    bad = [(a, 0), (-a, 0), (0, a), (0, -a)]
    corners = [(x, y) for x in (-1, 1) for y in (-1, 1)]
    good = bad + corners
    axes = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    axis_bad = tuple(support(bad, u) for u in axes)
    axis_good = tuple(support(good, u) for u in axes)
    assert axis_bad == axis_good == (a,) * 4
    assert all(h > 1 for h in axis_bad)
    print('Exact signed-axis supports for both spectra:', ', '.join(map(str, axis_bad)))
    print('Both spectra pass all four signed-axis checks against threshold 1.')

    u = (1, 1)
    norm_sq = sum(x * x for x in u)
    h_bad = support(bad, u)
    h_good = support(good, u)
    ratio_bad = h_bad ** 2 / norm_sq
    ratio_good = Q(h_good ** 2, norm_sq)
    assert ratio_bad == Q(25, 32) < 1 < ratio_good == 2
    print(f'Diagonal squared support / squared norm: axes-only={ratio_bad}, augmented={ratio_good}, required >= 1')

    assert all(corner in good for corner in corners)
    print('Augmented spectrum contains the four corners of the unit square, so its hull contains the unit disk.')
    print('Axes-only spectrum fails unit-disk containment despite identical exact signed-axis scores.')


if __name__ == '__main__':
    main()
