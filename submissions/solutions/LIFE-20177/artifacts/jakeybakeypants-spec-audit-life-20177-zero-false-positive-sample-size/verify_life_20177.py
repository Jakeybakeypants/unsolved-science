from math import isclose


def upper_false_positive_rate(negative_count, alpha=0.05):
    return 1 - alpha ** (1 / negative_count)


def main():
    true_positives = 95
    positive_count = 100
    false_positives = 0
    rate_ceiling = 0.01
    weak_count = 3
    minimum_count = next(
        count for count in range(1, 1000)
        if upper_false_positive_rate(count) <= rate_ceiling
    )
    assert minimum_count == 299
    assert upper_false_positive_rate(weak_count) > rate_ceiling
    assert upper_false_positive_rate(minimum_count - 1) > rate_ceiling
    for negative_count in (weak_count, minimum_count):
        upper = upper_false_positive_rate(negative_count)
        assert isclose((1 - upper) ** negative_count, 0.05)
        print(f'Sensitivity: {true_positives}/{positive_count}; observed false positives: '
              f'{false_positives}/{negative_count}; exact one-sided 95% '
              f'upper false-positive rate: {upper:.3%}')
    bad_rate = 0.5
    chance_of_zero = (1 - bad_rate) ** weak_count
    assert chance_of_zero == 0.125
    print(f'At a true false-positive rate of {bad_rate:.0%}, three independent '
          f'negatives give zero false positives with probability {chance_of_zero:.1%}.')
    print(f'Zero events require at least {minimum_count} independent negatives '
          f'to bound the false-positive rate at {rate_ceiling:.0%} with 95% confidence.')


if __name__ == '__main__':
    main()
