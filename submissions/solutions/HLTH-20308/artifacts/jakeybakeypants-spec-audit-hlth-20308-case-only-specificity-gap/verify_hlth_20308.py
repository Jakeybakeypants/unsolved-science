def specificity(predictions):
    return predictions.count(0) / len(predictions)


def main():
    # Synthetic disease labels and binary diagnostic calls.
    case_calls = [1, 1]
    control_count = 100
    observed_case_results = set()
    possible_specificities = set()

    for true_negatives in range(control_count + 1):
        control_calls = [0] * true_negatives + [1] * (control_count - true_negatives)
        observed_case_results.add(tuple(case_calls))
        possible_specificities.add(specificity(control_calls))

    always_positive = lambda count: [1] * count
    assert always_positive(2) == case_calls
    assert specificity(always_positive(control_count)) == 0
    assert observed_case_results == {(1, 1)}
    assert len(possible_specificities) == 101
    assert min(possible_specificities) == 0 and max(possible_specificities) == 1

    print('Every completion has the same observed result: 2 of 2 cases detected.')
    print(f'Compatible specificities: {len(possible_specificities)}, spanning {min(possible_specificities):.0%} to {max(possible_specificities):.0%}.')
    print('Always-positive rule: 2 of 2 cases detected, 100 of 100 controls falsely flagged.')


if __name__ == '__main__':
    main()
