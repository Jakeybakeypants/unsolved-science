from math import exp, expm1, isclose


def ultimate(x):
    return 0.5 * exp(-x)


def generator_residual(x, a):
    # Unit-rate exponential claims; value 1 after strict ruin.
    # The post-jump expectation integrates over claims below and above x.
    u = ultimate(x)
    after_jump = (0.5 * x + 1.0) * exp(-x)
    return a * (-(1.0 + x) * u + after_jump - u)


def first_claim_ruin_lower(x, a, deadline, bins=10000):
    # In intrinsic time s, the first claim has rate one.
    # Its ruin probability decreases with s, so right endpoints
    # give a lower sum with exact first-arrival interval weights.
    h = a * deadline / bins
    interval_factor = -expm1(-h)
    return sum(
        exp(-i * h) * interval_factor
        * exp(1.0 - (1.0 + x) * exp((i + 1) * h))
        for i in range(bins)
    )


def main():
    x = 0.25
    slow, fast, deadline = 0.1, 10.0, 1.0
    residual = max(abs(generator_residual(z, a))
                   for z in (0.0, x, 0.5, 1.0, 4.0, 10.0)
                   for a in (slow, fast))
    assert isclose(residual, 0.0, abs_tol=1e-12)
    slow_upper = -expm1(-slow * deadline)
    fast_lower = first_claim_ruin_lower(x, fast, deadline)
    gap = fast_lower - slow_upper
    assert gap > 0.15
    print('Exact common ultimate ruin curve: psi(x) = exp(-x) / 2')
    print(f'At x={x:g}, both ultimate probabilities = {ultimate(x):.9f}')
    print(f'Maximum stopped-generator residual on check grid = {residual:.3g}')
    print(f'At calendar deadline T={deadline:g}:')
    print(f'  Slow model (a={slow:g}): ruin probability <= {slow_upper:.9f}')
    print(f'  Fast model (a={fast:g}): ruin probability >= {fast_lower:.9f}')
    print(f'  Certified probability separation, before rounding: {gap:.9f}')


if __name__ == '__main__':
    main()
