from fractions import Fraction


def determinant(matrix):
    (a, b), (c, d) = matrix
    return a * d - b * c


def add_covariances(first, second):
    return tuple(tuple(a + b for a, b in zip(left, right))
                 for left, right in zip(first, second))


def main():
    # Covariances are in units of 1/1000 dex squared.
    positive = ((5, 4), (4, 5))
    negative = ((5, -4), (-4, 5))
    models = ((positive, negative), (negative, positive))
    observed_covariances = []
    correlations = []

    for label, (intrinsic, error) in zip(('A', 'B'), models):
        for matrix in (intrinsic, error):
            assert matrix[0][0] > 0 and determinant(matrix) > 0
        assert error[0][0] == error[1][1] == 5
        observed = add_covariances(intrinsic, error)
        correlation = Fraction(intrinsic[0][1], intrinsic[0][0])
        observed_covariances.append(observed)
        correlations.append(correlation)
        print(f'Model {label}: intrinsic correlation {correlation}, '
              f'error covariance {error[0][1]}, observed covariance {observed}')

    assert observed_covariances[0] == observed_covariances[1] == ((10, 0), (0, 10))
    gap = abs(correlations[0] - correlations[1])
    assert gap == Fraction(8, 5)
    # Equal means and covariances give exactly the same Gaussian law.
    # The two models therefore give every sign decision the same output law.
    print('KL divergence between the observed Gaussian laws: 0')
    print(f'Gap between intrinsic correlations: {gap}')
    print(f'Maximum sign-classification accuracy under equal prior odds: {Fraction(1, 2)}')


if __name__ == '__main__':
    main()
