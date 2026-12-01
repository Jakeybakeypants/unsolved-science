from fractions import Fraction as F


def main():
    # log(2) = 2 * sum_{k>=0} z**(2*k+1)/(2*k+1), z = 1/3.
    # Bound the omitted terms by replacing their denominators by 17.
    z = F(1, 3)
    log2_lo = 2 * sum(z**(2*k+1) / (2*k+1) for k in range(8))
    log2_hi = log2_lo + 2 * z**17 / (17 * (1-z*z))
    t = F(693, 1000)
    assert log2_lo > t

    # Euler's constant satisfies gamma > H_n - log(n+1).
    # log(129) = 7*log(2) + log(1+1/128) < 7*log2_hi + 1/128.
    gamma_lo = sum(F(1, k) for k in range(1, 129)) - 7*log2_hi - F(1, 128)
    assert gamma_lo > F(57, 100)

    # Positive Taylor terms prove log(log(2)) > -37/100.
    a = F(37, 100)
    assert t * (1 + a + a*a/2 + a**3/6) > 1

    # PV li(2) = gamma + log(log(2)) + sum_{k>=1} log(2)**k/(k*k!).
    # All omitted terms are positive; replace log(2) by t in the first three.
    li2_lo = F(57, 100) - a + t + t*t/4 + t**3/18
    assert li2_lo > F(103, 100)

    pi2 = sum(all(n % d for d in range(2, n)) for n in range(2, 3))
    offset_li2 = F(0)  # Integral from 2 to 2.
    assert offset_li2 < pi2 < li2_lo
    print('Offset integral: pi(2) - integral_2^2 dt/log(t) =', pi2 - offset_li2)
    print('Principal-value integral: li(2) >', li2_lo, '> 103/100')
    print('Principal-value integral: pi(2) - li(2) < -3/100')
    print('On x >= 2, the offset target has minimum 2; the principal-value target has no crossing on [2, 3), since pi(x)=1 and li is increasing there.')


if __name__ == '__main__':
    main()
