from statistics import mean


def build_trial(treated_true_shift):
    observed = []
    true_followup = []
    for offset in range(-9, 11):
        for _ in range(10):
            for arm in (0, 1):
                baseline = 65 + offset
                true_score = 60 + offset + arm * treated_true_shift
                rating_bias = arm * (-20 - treated_true_shift)
                reported_score = true_score + rating_bias
                observed.append((arm, baseline, reported_score))
                true_followup.append(true_score)
    return observed, true_followup


def effect_on_change(records, followup):
    changes = {0: [], 1: []}
    for (arm, baseline, _), score in zip(records, followup, strict=True):
        changes[arm].append(score - baseline)
    return mean(changes[1]) - mean(changes[0])


def main():
    benefit_records, benefit_truth = build_trial(-20)
    harm_records, harm_truth = build_trial(10)
    assert benefit_records == harm_records
    reported = [score for _, _, score in benefit_records]
    for values in (reported, benefit_truth, harm_truth):
        assert all(0 <= score <= 100 for score in values)
    reported_effect = effect_on_change(benefit_records, reported)
    benefit_effect = effect_on_change(benefit_records, benefit_truth)
    harm_effect = effect_on_change(harm_records, harm_truth)
    assert (reported_effect, benefit_effect, harm_effect) == (-20, -20, 10)
    print(f'Identical observed arm, baseline, and follow-up records: {len(benefit_records)}')
    print('Treatment minus control change, in points on a synthetic severity scale:')
    print(f'Reported effect in both worlds: {reported_effect:+.1f}')
    print(f'True effect with unbiased ratings: {benefit_effect:+.1f}')
    print(f'True effect with differential rating bias: {harm_effect:+.1f}')
    print('Lower severity is better. The same records support opposite true effect signs.')


if __name__ == '__main__':
    main()
