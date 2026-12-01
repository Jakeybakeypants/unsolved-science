from fractions import Fraction as F


def covariance(groups, tau2, sigma2):
    return tuple(
        tuple(tau2 * (gi == gj) + sigma2 * (i == j)
              for j, gj in enumerate(groups))
        for i, gi in enumerate(groups)
    )


def main():
    # Independent Gaussian random intercepts and residuals, with fixed mean zero.
    a = (F(1), F(3))
    b = (F(3), F(1))
    for n in (2, 16, 128):
        groups = tuple(range(n))
        expected = tuple(tuple(F(4) * (i == j) for j in range(n))
                         for i in range(n))
        assert covariance(groups, *a) == covariance(groups, *b) == expected
        print(f'n={n}: both exact covariance matrices are 4 times the identity')
    assert sum(a) == sum(b) == 4
    print('For every singleton sample size, zero mean and equal covariance imply identical Gaussian laws.')

    midpoint = (a[0] + b[0]) / 2
    lower_bound = ((b[0] - a[0]) / 2) ** 2
    assert a[0] + b[0] == 2 * midpoint
    assert (a[0] ** 2 + b[0] ** 2) / 2 == midpoint ** 2 + lower_bound
    assert midpoint == 2 and lower_bound == 1
    print(f'Average squared-error risk under the common law is E[(T - {midpoint})^2] + {lower_bound}.')
    print(f'Worst-case MSE across the two parameter points is at least {lower_bound} for every sample size.')

    groups = (0, 0, 1, 1)
    ca, cb = covariance(groups, *a), covariance(groups, *b)
    assert ca[0][0] == cb[0][0] == 4
    assert (ca[0][1], cb[0][1]) == (1, 3)
    assert ca[0][2] == cb[0][2] == 0
    print(f'With two observations per group, within-group covariance distinguishes the points: {ca[0][1]} vs {cb[0][1]}.')


if __name__ == '__main__':
    main()
