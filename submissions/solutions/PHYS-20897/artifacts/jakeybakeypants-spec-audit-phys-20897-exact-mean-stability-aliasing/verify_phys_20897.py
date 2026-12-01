from fractions import Fraction


def main():
    # Let tau = log(2) and dX = -(3/2) X dt + sigma X(t-tau) dW.
    # With deterministic history X(s)=1, the mean is exp(-3t/2)
    # and the second moment satisfies m' = -3m + sigma^2 m(t-tau).
    # A comparison function exp(r*t) has delayed multiplier 2**(-r).
    # On [-tau, 0], exp(t) <= 1 <= exp(-t) by monotonicity.
    # The integrating-factor formula propagates these bounds one delay
    # interval at a time because the delayed coefficient is positive.
    stable_rate, stable_variance = -1, 1
    unstable_rate, unstable_variance = 1, 8
    two = Fraction(2)
    assert stable_rate == -3 + stable_variance * two ** (-stable_rate)
    assert unstable_rate == -3 + unstable_variance * two ** (-unstable_rate)

    n = 20
    common_mean = two ** (-(3 * n // 2))
    stable_upper = two ** (stable_rate * n)
    unstable_lower = two ** (unstable_rate * n)
    ratio_lower = unstable_lower / stable_upper
    assert common_mean == Fraction(1, 1073741824)
    assert stable_upper < 1 < unstable_lower
    assert ratio_lower == 1099511627776

    print('Both models have identical means for every t >= 0.')
    print(f'At t = {n} log(2), the exact common mean is {common_mean}.')
    print(f'Stable model second moment <= {stable_upper}.')
    print(f'Unstable model second moment >= {unstable_lower}.')
    print(f'Unstable-to-stable second-moment ratio >= {ratio_lower}.')


if __name__ == '__main__':
    main()
