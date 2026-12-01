from fractions import Fraction as Q


def integral_gap(slope, length):
    left = slope**4 * length**5 / 5
    right = (slope * length**2 / 2)**3
    return left - right


def main():
    slope = Q(1)
    cutoff = 8 * slope / 5
    lengths = [cutoff * Q(k, 256) for k in range(1, 257)]
    gaps = [integral_gap(slope, length) for length in lengths]
    for length, gap in zip(lengths, gaps, strict=True):
        assert gap == slope**3 * length**5 * (8 * slope - 5 * length) / 40
    assert all(gap >= 0 for gap in gaps)
    assert gaps[-1] == 0

    holdout = Q(2)
    left = slope**4 * holdout**5 / 5
    right = (slope * holdout**2 / 2)**3
    gap = integral_gap(slope, holdout)
    assert left == Q(32, 5) and right == 8 and gap == Q(-8, 5)

    print(f'Exact rational checks passed: {len(gaps)}/{len(gaps)}')
    print(f'Factorized gap: c^3 L^5 (8c - 5L)/40; for c=1 the inequality holds exactly when 0 < L <= {cutoff}.')
    print(f'Same function f(x)=x at L={holdout}: left={left}, right={right}, gap={gap}, ratio={left / right}.')
    print('Exact evidence for the bounded claim is not evidence of universal validity over positive lengths.')


if __name__ == '__main__':
    main()
