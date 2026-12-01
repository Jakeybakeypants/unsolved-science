from fractions import Fraction as Q


def prefix_max(c, steps):
    x = peak = Q(0)
    for _ in range(steps):
        x = x * x + c
        peak = max(peak, x)
    return peak


def main():
    steps = 14
    good_c = Q(1, 4)
    delta = Q(1, 2 ** (steps + 2))
    bad_c = good_c + delta
    peaks = [prefix_max(c, steps) for c in (good_c, bad_c)]
    assert all(peak < Q(3, 4) for peak in peaks)
    print(f'Exact prefix check at escape radius 2: PASS for both c={good_c} and c={bad_c}')
    print(f'All iterates from step 0 through step {steps} are below 3/4 in both cases.')

    # The map is increasing on [0, 1/2] and maps that interval into itself.
    endpoint = Q(1, 2)
    assert 0 <= good_c <= endpoint * endpoint + good_c == endpoint
    print('First orbit: [0, 1/2] is invariant, so the orbit is bounded.')

    # For the second map, x_next - x = (x - 1/2)^2 + delta >= delta.
    # Induction therefore gives x_n >= n * delta, without iterating to n.
    n = 2 // delta + 1
    lower = n * delta
    assert bad_c > 0 and lower > 2
    # Once x > 2, x_next > x^2 > 2*x, so the orbit diverges.
    print(f'Second orbit: x_{n} >= {lower} > 2, after which it diverges.')
    print('Identical exact prefix verdicts, opposite infinite-orbit verdicts.')


if __name__ == '__main__':
    main()
