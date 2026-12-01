COHORT_SIZE = 10000
CASE_COUNT = 100
EARLY_DEADLINE = 28
FOLLOWUP_DEADLINE = 180


def make_reports(true_positives, false_positives, case_report_day):
    reports = [None] * COHORT_SIZE
    reports[:true_positives] = [case_report_day] * true_positives
    reports[CASE_COUNT:CASE_COUNT + false_positives] = [10] * false_positives
    return reports


def score(reports, deadline):
    true_positives = sum(day is not None and day <= deadline for day in reports[:CASE_COUNT])
    true_negatives = sum(day is None or day > deadline for day in reports[CASE_COUNT:])
    return (
        true_positives / CASE_COUNT,
        true_negatives / (COHORT_SIZE - CASE_COUNT),
        (true_positives + true_negatives) / COHORT_SIZE,
    )


def main():
    baseline = make_reports(80, 100, 14)
    prompt_candidate = make_reports(95, 25, 14)
    delayed_candidate = make_reports(95, 25, 90)

    baseline_final = score(baseline, FOLLOWUP_DEADLINE)
    prompt_final = score(prompt_candidate, FOLLOWUP_DEADLINE)
    delayed_final = score(delayed_candidate, FOLLOWUP_DEADLINE)
    assert delayed_final == prompt_final
    assert all(candidate > reference for candidate, reference in zip(delayed_final, baseline_final))
    assert score(baseline, EARLY_DEADLINE)[0] == 0.80
    assert score(prompt_candidate, EARLY_DEADLINE)[0] == 0.95
    assert score(delayed_candidate, EARLY_DEADLINE)[0] == 0.0

    print('Synthetic benchmark: 100 affected and 9900 unaffected newborns')
    print('Method | Day-180 sensitivity | Day-180 specificity | Day-180 accuracy | Day-28 sensitivity')
    for name, reports in [('Illustrative baseline', baseline), ('Prompt candidate', prompt_candidate), ('Delayed candidate', delayed_candidate)]:
        sensitivity, specificity, accuracy = score(reports, FOLLOWUP_DEADLINE)
        early_sensitivity = score(reports, EARLY_DEADLINE)[0]
        print(f'{name} | {sensitivity:.2%} | {specificity:.2%} | {accuracy:.2%} | {early_sensitivity:.2%}')


if __name__ == '__main__':
    main()
