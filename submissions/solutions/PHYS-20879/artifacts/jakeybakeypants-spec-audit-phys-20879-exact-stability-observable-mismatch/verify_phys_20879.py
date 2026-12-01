from fractions import Fraction


def moment_rate(drift, diffusion, order):
    # The Ito generator maps x**p to lambda_p * x**p.
    return order * drift + Fraction(order * (order - 1), 2) * diffusion**2


def rates(drift, diffusion):
    # The explicit solution has log drift a - b^2/2.
    # Brownian motion divided by time tends to zero almost surely.
    return (
        moment_rate(drift, diffusion, 1),
        drift - diffusion**2 / 2,
        moment_rate(drift, diffusion, 2),
    )


def main():
    a = Fraction(-1)
    stable = rates(a, Fraction(1))
    unstable = rates(a, Fraction(2))
    assert stable == (-1, Fraction(-3, 2), -1)
    assert unstable == (-1, -3, 2)
    assert stable[0] == unstable[0] < 0
    assert stable[1] < 0 and unstable[1] < 0
    assert stable[2] < 0 < unstable[2]
    print('Scalar Ito model: dX = -X dt + b X dW, X(0) = 1')
    print('b | mean rate | almost-sure log rate | second-moment rate')
    for b, row in ((1, stable), (2, unstable)):
        print(f'{b} | {row[0]} | {row[1]} | {row[2]}')
    print('Both means equal exp(-t) at every t; both paths decay almost surely.')
    print('Second moments are exp(-t) and exp(2*t), respectively.')
    assert -1 / stable[2] == 1
    print('Expected infinite-horizon integral of X^2: 1 versus infinity.')
    print('Exact verification of mean decay does not verify mean-square stability.')


if __name__ == '__main__':
    main()
