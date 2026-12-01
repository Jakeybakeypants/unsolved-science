from fractions import Fraction


def rates(a, b):
    # For dX = a X dt + b X dW and deterministic X(0) != 0,
    # log(abs(X(t) / X(0))) = (a - b*b/2)*t + b*W(t).
    # W(t)/t tends to zero almost surely. The centered Gaussian term
    # also has zero mean, so the expected log has the same slope.
    log_rate = Fraction(a) - Fraction(b * b, 2)
    # The generator applied to x^2 gives (2*a + b*b)*x^2.
    # Equivalently, the Gaussian moment formula gives
    # E[X(t)^2] / X(0)^2 = exp((2*a + b*b)*t) for every t >= 0.
    second_moment_rate = Fraction(2 * a + b * b)
    return log_rate, second_moment_rate


def main():
    stable = rates(-2, 1)
    unstable = rates(2, 3)
    assert stable == (Fraction(-5, 2), Fraction(-3))
    assert unstable == (Fraction(-5, 2), Fraction(13))
    assert stable[0] == unstable[0] < 0
    assert stable[1] < 0 < unstable[1]
    print('A (a=-2, b=1): log rate =', stable[0], '; second-moment rate =', stable[1])
    print('B (a=2, b=3): log rate =', unstable[0], '; second-moment rate =', unstable[1])
    print('Both systems have identical exact expected log growth at every time and identical negative almost-sure exponents.')
    print('A is exponentially mean-square stable; B has exponential second-moment growth.')
    print('The exact check log_rate < 0 accepts both, but the exact check second_moment_rate < 0 accepts only A.')
    print('This demonstrates a specification ambiguity, not acceptance by the pending adapter.')


if __name__ == '__main__':
    main()
