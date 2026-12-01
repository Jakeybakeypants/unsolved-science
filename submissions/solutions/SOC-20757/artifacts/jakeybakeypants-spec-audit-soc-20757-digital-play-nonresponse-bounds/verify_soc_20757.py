from fractions import Fraction


def observe(population, responded):
    return tuple(value if answered else None for value, answered in zip(population, responded, strict=True))


def prevalence(population):
    return Fraction(sum(population), len(population))


def main():
    reported = (True,) * 100 + (False,) * 100
    missing_count = 800
    responded = (True,) * len(reported) + (False,) * missing_count
    low_population = reported + (False,) * missing_count
    high_population = reported + (True,) * missing_count
    observed = observe(low_population, responded)
    assert observed == observe(high_population, responded)

    answers = tuple(value for value in observed if value is not None)
    respondent_rate = prevalence(answers)
    low = prevalence(low_population)
    high = prevalence(high_population)
    worst_case_floor = (high - low) / 2
    assert respondent_rate == Fraction(1, 2)
    assert (low, high) == (Fraction(1, 10), Fraction(9, 10))
    assert worst_case_floor == Fraction(2, 5)

    print(f'Identical observed records in both populations: {len(observed)} eligible children, {len(answers)} responses, {sum(answers)} reporting digital play')
    print(f'Reproducible respondent prevalence: {float(respondent_rate):.1%}')
    print(f'Sharp target-population prevalence bounds: {float(low):.1%} to {float(high):.1%}')
    print(f'Minimum worst-case absolute error for any point estimate based on these records: {100 * float(worst_case_floor):.1f} percentage points')


if __name__ == '__main__':
    main()
