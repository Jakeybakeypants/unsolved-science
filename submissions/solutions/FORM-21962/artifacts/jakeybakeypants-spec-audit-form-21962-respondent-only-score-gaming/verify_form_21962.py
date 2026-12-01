from fractions import Fraction


def main():
    # Binary indicator for whether a respondent's comment contains a theme.
    observed = (1,) * 80 + (0,) * 20
    world_a = observed + (0,) * 100
    world_b = observed + (1,) * 100
    baseline = Fraction(1, 2)
    estimate = Fraction(sum(observed), len(observed))
    respondent_rate = estimate
    rate_a = Fraction(sum(world_a), len(world_a))
    rate_b = Fraction(sum(world_b), len(world_b))
    lower_bound = abs(rate_b - rate_a) / 2

    assert world_a[:len(observed)] == world_b[:len(observed)]
    assert abs(estimate - respondent_rate) == 0
    assert abs(baseline - respondent_rate) == Fraction(3, 10)
    assert abs(estimate - rate_a) == Fraction(2, 5)
    assert abs(baseline - rate_a) == Fraction(1, 10)
    assert lower_bound == Fraction(1, 4)

    print('Illustrative benchmark with absolute error and a constant 0.50 baseline')
    print(f'Respondent target errors, baseline and candidate: {float(abs(baseline - respondent_rate)):.2f}, {float(abs(estimate - respondent_rate)):.2f}')
    print(f'Population target errors in world A, baseline and candidate: {float(abs(baseline - rate_a)):.2f}, {float(abs(estimate - rate_a)):.2f}')
    print(f'Identical observed records, different population prevalences: {float(rate_a):.2f}, {float(rate_b):.2f}')
    print(f'Worst-case absolute error lower bound for any point estimate from these records: {float(lower_bound):.2f}')


if __name__ == '__main__':
    main()
