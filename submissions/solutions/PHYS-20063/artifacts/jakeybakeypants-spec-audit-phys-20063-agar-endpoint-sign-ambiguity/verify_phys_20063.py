from fractions import Fraction as F
from math import comb


def count_pmf(n, p):
    return tuple(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1))


def observed_rates(fruiting, sensitivity):
    # A positive call requires actual fruiting and its detection.
    return tuple(q * s for q, s in zip(fruiting, sensitivity, strict=True))


def main():
    fruit_a = (F(3, 8), F(5, 8))
    fruit_b = (F(7, 8), F(5, 8))
    p_a = observed_rates(fruit_a, (F(2, 3), F(3, 5)))
    p_b = observed_rates(fruit_b, (F(2, 7), F(3, 5)))
    assert p_a == p_b == (F(1, 4), F(3, 8))
    n = 8
    a0, a1 = (count_pmf(n, p) for p in p_a)
    b0, b1 = (count_pmf(n, p) for p in p_b)
    tv = sum(abs(x * y - u * v) for x, u in zip(a0, b0) for y, v in zip(a1, b1)) / 2
    assert tv == 0
    observed = p_a[1] - p_a[0]
    effect_a = fruit_a[1] - fruit_a[0]
    effect_b = fruit_b[1] - fruit_b[0]
    assert effect_a > 0 > effect_b
    lower, upper = p_a[1] - 1, 1 - p_a[0]
    print(f'Exact positive-call rates (control, treatment): {p_a[0]}, {p_a[1]}')
    print(f'Joint count distributions: {(n + 1)**2} outcomes, total variation = {tv}')
    print(f'Positive-call contrast: +{observed}')
    print(f'Actual-fruiting contrasts: +{effect_a} in model A, {effect_b} in model B')
    print(f'Sharp actual-fruiting contrast bounds even with exact call rates: [{lower}, {upper}]')
    print('Equal Bernoulli rates imply equal count laws for every sample size under independent scoring.')


if __name__ == '__main__':
    main()
