from fractions import Fraction as Q
from math import isqrt
from random import Random


def good_norm_sq(v):
    return sum((x * x for x in v.values()), Q(0))


def other_norm_sq(v, hidden):
    a = abs(v.get(hidden, Q(0)))
    rest_sq = good_norm_sq(v) - a * a
    if not a:
        return rest_sq
    n = isqrt(rest_sq.numerator)
    d = isqrt(rest_sq.denominator)
    assert n * n == rest_sq.numerator and d * d == rest_sq.denominator
    return (Q(n, d) + a) ** 2


def main():
    rng = Random(21240)
    probes = [
        {j: Q(rng.randint(-9, 9), rng.randint(1, 9)) for j in rng.sample(range(128), 8)}
        for _ in range(512)
    ]
    hidden = 1 + max(j for v in probes for j in v)
    disagreements = sum(good_norm_sq(v) != other_norm_sq(v, hidden) for v in probes)
    assert disagreements == 0
    print(f'Exact squared-norm disagreements: {disagreements}/{len(probes)}; hidden axis: {hidden}')
    assert good_norm_sq({0: Q(1)}) == other_norm_sq({0: Q(1)}, hidden) == 1
    assert good_norm_sq({hidden: Q(1)}) == other_norm_sq({hidden: Q(1)}, hidden) == 1
    for k in (4, 12, 24):
        t = Q(1, 2 ** k)
        for sign in (-1, 1):
            v = {0: Q(1), hidden: sign * t}
            assert good_norm_sq(v) == 1 + t * t <= (1 + t * t / 2) ** 2
            assert other_norm_sq(v, hidden) == (1 + t) ** 2
        lower_ratio = t / (t * t)
        assert lower_ratio == 2 ** k
        print(f't={t}: Hilbert modulus/t^2 <= 1/2; other modulus/t^2 >= {lower_ratio}')
    print('The other norm has modulus exactly t by the triangle inequality and the displayed unit pair, so no power bound with exponent p > 1 exists.')


if __name__ == '__main__':
    main()
