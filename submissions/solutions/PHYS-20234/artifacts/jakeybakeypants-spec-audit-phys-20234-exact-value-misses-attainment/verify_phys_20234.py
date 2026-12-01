from fractions import Fraction as F


def continuous_score(eps):
    half = F(1, 2)
    # On the central interval use r = (t - 1/2) / eps.
    # The state there is a - eps*r*r/2, with derivative -r.
    a = half - eps / 2
    assert a - eps / 2 == half - eps
    # Integrate the two outer ramps and the central polynomial exactly.
    outer = 2 * (half - eps)**3 / 3
    inner = 2 * eps * (a*a - a*eps / 3 + eps*eps / 20)
    return outer + inner


def main():
    half = F(1, 2)
    exact_bound = 2 * half**3 / 3
    assert exact_bound == F(1, 12)
    print('Exact common supremum:', exact_bound)
    print('Witness: maximize integral x(t)^2 on [0,1], with x prime = u,')
    print('x(0) = x(1) = 0, and |u| <= 1.')
    print('Both endpoints and the derivative bound imply |x(t)| <= min(t, 1-t).')
    print('Measurable controls: the tent reaches 1/12 using slopes +1 and -1.')
    print('Continuous controls: equality forces the positive or negative tent.')
    print('The tent slopes differ by 2 at the midpoint, so neither tent is C1.')
    for n in (4, 16, 64, 256):
        eps = F(1, n)
        score = continuous_score(eps)
        gap = exact_bound - score
        assert gap == eps**2 / 3 - 4 * eps**3 / 15
        assert gap > 0
        print(f'Continuous control: smoothing width {2*eps}, score {score}, exact gap {gap}')
    print('The exact gap formula tends to zero: same supremum, opposite attainment verdicts.')
    print('This witnesses a specification ambiguity, not a tested adapter bypass.')


if __name__ == '__main__':
    main()
