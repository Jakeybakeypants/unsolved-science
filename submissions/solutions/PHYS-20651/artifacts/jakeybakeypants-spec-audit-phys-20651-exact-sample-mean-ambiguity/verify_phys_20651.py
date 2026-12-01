from fractions import Fraction


def value(coefficients, point):
    return sum(coefficient * point ** degree
               for degree, coefficient in enumerate(coefficients))


def mean(coefficients):
    return sum(Fraction(coefficient, degree + 1)
               for degree, coefficient in enumerate(coefficients))


def main():
    samples = (Fraction(0), Fraction(1, 2), Fraction(1))
    constant = (1,)
    # 1 + 840 * t^2 * (t - 1/2)^2 * (t - 1)^2
    variable = (1, 0, 210, -1260, 2730, -2520, 840)
    observations = tuple(value(constant, point) for point in samples)
    alternate = tuple(value(variable, point) for point in samples)
    assert observations == alternate == (1, 1, 1)
    submitted_mean = sum(observations) / len(observations)
    sample_residual = max(abs(reported - observed)
                          for reported, observed in zip(observations, alternate))
    constant_mean = mean(constant)
    variable_mean = mean(variable)
    relative_error = abs(submitted_mean - variable_mean) / variable_mean
    assert sample_residual == 0
    assert (constant_mean, variable_mean, relative_error) == (1, 2, Fraction(1, 2))
    print('Both histories have exact observations:', tuple(map(int, observations)))
    print('Maximum exact sample residual:', sample_residual)
    print('Submitted sample mean:', submitted_mean)
    print('Exact time means on [0, 1]:', constant_mean, 'and', variable_mean)
    print('Relative error of submitted mean for the second history:', relative_error, '(50%)')


if __name__ == '__main__':
    main()
