from fractions import Fraction as Q


def smooth_profile(x, samples):
    # Even reflection gives a periodic profile of period 2.
    x = abs((x + 1) % 2 - 1)
    for (left_x, left_u), (right_x, right_u) in zip(samples, samples[1:]):
        if x <= right_x:
            t = (x - left_x) / (right_x - left_x)
            return left_u + (right_u - left_u) * t**2 * (3 - 2 * t)
    raise AssertionError('Sample grid must end at 1')


def main():
    depth = 16
    # Exact samples of 1 - sqrt(abs(x)) on the positive half-period.
    samples = [(Q(0), Q(1))] + [
        (Q(1, 4**k), 1 - Q(1, 2**k)) for k in range(depth, -1, -1)
    ]
    error = max(abs(smooth_profile(x, samples) - u) for x, u in samples)
    assert error == 0
    for x, u in samples[1:]:
        assert (1 - u)**2 == x and 1 - u > 0

    # Below the first sample, the impostor has a quadratic crest deficit.
    h, u_h = samples[1]
    amplitude = 1 - u_h
    x = h / 4**8
    deficit = 1 - smooth_profile(x, samples)
    assert deficit == amplitude * (x / h)**2 * (3 - 2 * x / h)
    cusp_deficit = amplitude / 2**8
    assert cusp_deficit**2 == x
    assert 0 < deficit / cusp_deficit < Q(1, 10**6)

    print(f'Exact agreement at {len(samples)} crest and positive-side nodes')
    print(f'Maximum absolute sample error: {error}')
    print(f'Off-grid distance from crest: {x}')
    print(f'Exact smooth-to-cusped deficit ratio: {deficit / cusp_deficit}')
    print('As x tends to zero, the normalized deficit tends to 0 for the C1 profile and equals 1 for the square-root profile.')


if __name__ == '__main__':
    main()
