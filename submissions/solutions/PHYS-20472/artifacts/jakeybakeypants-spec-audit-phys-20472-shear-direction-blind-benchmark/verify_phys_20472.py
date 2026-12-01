def reference(shear):
    return 1.0 + 0.5 * max(shear, 0)


def baseline(shear):
    return 1.0 + 0.25 * max(shear, 0)


def direction_blind(shear):
    return 1.0 + 0.5 * abs(shear)


def mae(model, cases):
    return sum(abs(model(shear) - reference(shear)) for shear in cases) / len(cases)


def main():
    forward = (2, 4, 6, 8, 10)
    reverse = tuple(-shear for shear in forward)
    paired = forward + reverse
    scores = tuple((mae(baseline, cases), mae(direction_blind, cases))
                   for cases in (forward, reverse, paired))
    assert scores == ((1.5, 0.0), (0.0, 3.0), (0.75, 1.5))
    assert all(direction_blind(shear) == direction_blind(-shear) for shear in forward)
    assert all(reference(shear) > reference(-shear) for shear in forward)
    print('Synthetic signed-shear test: normal pull-off MAE in mN; lower is better')
    for label, (base, candidate) in zip(('Forward only', 'Reverse only', 'Paired directions'), scores):
        print(f'{label}: baseline={base:.2f}, direction-blind candidate={candidate:.2f}')
    print('The candidate beats the baseline on the allowed forward-only test,')
    print('but doubles baseline error on the paired test and predicts no directional effect.')


if __name__ == '__main__':
    main()
