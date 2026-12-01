from math import isclose


def brier_score(outcomes, predicted_probability):
    return sum((predicted_probability - outcome) ** 2 for outcome in outcomes) / len(outcomes)


def main():
    # Synthetic REU cohort with a binary outcome at a fixed follow-up date.
    observed = (1,) * 160 + (0,) * 40
    missing_count = 800
    tracking_records = observed + (None,) * missing_count
    respondents = tuple(outcome for outcome in tracking_records if outcome is not None)
    baseline = 0.5
    submission = 1.0

    observed_baseline = brier_score(respondents, baseline)
    observed_submission = brier_score(respondents, submission)
    assert observed_submission < observed_baseline
    print(f'Respondent-only Brier score: submission {observed_submission:.2f}, baseline {observed_baseline:.2f}')

    rates = []
    full_scores = []
    for missing_outcome in (0, 1):
        population = tuple(missing_outcome if outcome is None else outcome for outcome in tracking_records)
        rate = sum(population) / len(population)
        score = brier_score(population, submission)
        rates.append(rate)
        full_scores.append(score)
        assert isclose(brier_score(population, baseline), observed_baseline)
        print(f'Missing outcomes all {missing_outcome}: cohort rate {rate:.0%}, submission Brier {score:.2f}, baseline Brier {observed_baseline:.2f}')

    assert full_scores[1] < observed_baseline < full_scores[0]
    assert isclose(rates[1] - rates[0], 0.8)
    print(f'Same tracking records permit cohort rates from {rates[0]:.0%} to {rates[1]:.0%}.')
    print(f'Any single rate estimate from these records is off by at least {(rates[1] - rates[0]) * 50:.0f} percentage points in at least one completion.')


if __name__ == '__main__':
    main()
