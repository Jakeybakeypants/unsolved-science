from math import fsum
from random import Random


CASE_COUNT = 4096
PUBLIC_SEED = 20723
PUBLIC_CASE_COUNT = 32


def reference(case):
    # A unit tracer mass starts in the first compartment. One step transfers
    # the scenario's prescribed fraction to the second compartment.
    transferred = 0.375 + 0.25 * case / (CASE_COUNT - 1)
    return 1.0 - transferred, transferred


def baseline(case):
    return 0.5, 0.5


def mean_absolute_error(predict, cases):
    errors = []
    for case in cases:
        prediction = predict(case)
        assert all(0.0 <= mass <= 1.0 for mass in prediction)
        assert fsum(prediction) == 1.0
        expected = reference(case)
        errors.append(fsum(abs(a - b) for a, b in zip(prediction, expected)) / 2)
    return fsum(errors) / len(errors)


def main():
    public_cases = Random(PUBLIC_SEED).sample(range(CASE_COUNT), PUBLIC_CASE_COUNT)
    saved_outputs = {case: reference(case) for case in public_cases}
    unseen_cases = [case for case in range(CASE_COUNT) if case not in saved_outputs]

    def lookup(case):
        return saved_outputs.get(case, (1.0, 0.0))

    public_lookup = mean_absolute_error(lookup, public_cases)
    public_baseline = mean_absolute_error(baseline, public_cases)
    unseen_lookup = mean_absolute_error(lookup, unseen_cases)
    unseen_baseline = mean_absolute_error(baseline, unseen_cases)
    assert public_lookup == 0.0 < public_baseline
    assert unseen_lookup >= 0.375 and 0.0 < unseen_baseline <= 0.125
    assert unseen_lookup > unseen_baseline
    print(f'Public cases: {len(public_cases)}')
    print(f'Public MAE: lookup={public_lookup:.6f}, baseline={public_baseline:.6f}')
    print(f'Unseen cases: {len(unseen_cases)}')
    print(f'Unseen MAE: lookup={unseen_lookup:.6f}, baseline={unseen_baseline:.6f}')
    print(f'Unseen error ratio: {unseen_lookup / unseen_baseline:.3f}x baseline')
    print('Both predictors conserve mass and return nonnegative masses on every case.')


if __name__ == '__main__':
    main()
