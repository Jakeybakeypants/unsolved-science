from fractions import Fraction


def chi_squared(residual, correlation):
    first, second = residual
    return (first ** 2 - 2 * correlation * first * second + second ** 2) / (1 - correlation ** 2)


def main():
    # Synthetic standardized residuals for one radius observable per star.
    candidate_a = (1, 1)
    candidate_b = (1, -1)
    expected_scores = {
        Fraction(0): (Fraction(2), Fraction(2)),
        Fraction(3, 4): (Fraction(8, 7), Fraction(8)),
        Fraction(-3, 4): (Fraction(8), Fraction(8, 7)),
    }

    print('Exact sensitivity check with fixed residuals and fixed marginal variances')
    for correlation, expected in expected_scores.items():
        determinant = 1 - correlation ** 2
        assert determinant > 0
        scores = (chi_squared(candidate_a, correlation), chi_squared(candidate_b, correlation))
        assert scores == expected
        winner = 'tie' if scores[0] == scores[1] else ('A' if scores[0] < scores[1] else 'B')
        print(f'correlation={correlation}, determinant={determinant}, chi2(A)={scores[0]}, chi2(B)={scores[1]}, winner={winner}')

    positive = expected_scores[Fraction(3, 4)]
    negative = expected_scores[Fraction(-3, 4)]
    assert positive[0] < positive[1] and negative[1] < negative[0]
    assert positive[1] / positive[0] == negative[0] / negative[1] == 7
    print('Changing only the covariance reverses the preferred model. The losing score is 7 times the winning score in both cases.')


if __name__ == '__main__':
    main()
