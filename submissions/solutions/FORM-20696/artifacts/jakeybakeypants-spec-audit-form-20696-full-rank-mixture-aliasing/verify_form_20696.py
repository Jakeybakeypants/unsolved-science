from collections import Counter
from fractions import Fraction as F


def pmf(lines, x):
    # Choose a component uniformly, then add independent noise of -1 or +1.
    counts = Counter(a + b * x + e for a, b in lines for e in (-1, 1))
    return {y: F(n, 2 * len(lines)) for y, n in counts.items()}


def total_variation(p, q):
    return sum(abs(p.get(y, 0) - q.get(y, 0)) for y in p.keys() | q.keys()) / 2


def variance(p):
    mean = sum(y * mass for y, mass in p.items())
    return sum(mass * (y - mean) ** 2 for y, mass in p.items())


def main():
    first = ((0, 2), (6, 4))
    second = ((0, 10), (6, -4))
    assert set(first) != set(second)

    # X is uniform on {0, 1}. The regressor vector is (1, X).
    design = (F(0), F(1))
    ex = sum(design) / len(design)
    ex2 = sum(x * x for x in design) / len(design)
    gram_det = ex2 - ex * ex
    assert gram_det == F(1, 4)

    joint_first = {(x, y): p / 2 for x in design for y, p in pmf(first, x).items()}
    joint_second = {(x, y): p / 2 for x in design for y, p in pmf(second, x).items()}
    observed_tv = total_variation(joint_first, joint_second)
    assert joint_first == joint_second and observed_tv == 0

    midpoint = F(1, 2)
    p, q = pmf(first, midpoint), pmf(second, midpoint)
    midpoint_tv = total_variation(p, q)
    v1, v2 = variance(p), variance(q)
    assert midpoint_tv == 1 and v1 - v2 == 12

    print('Distinct unordered coefficient sets:', first, second)
    print('Population design Gram determinant:', gram_det)
    print('Observed joint-law total variation:', observed_tv)
    print('Likelihoods are identical for every iid sample from the observed design.')
    print('Conditional total variation at x = 1/2:', midpoint_tv)
    print('Conditional variances at x = 1/2:', v1, 'versus', v2)


if __name__ == '__main__':
    main()
