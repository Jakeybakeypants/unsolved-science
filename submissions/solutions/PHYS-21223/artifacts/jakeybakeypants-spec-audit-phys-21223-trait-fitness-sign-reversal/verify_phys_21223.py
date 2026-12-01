from fractions import Fraction as F


def summarize(propensity, fitness):
    joint = {}
    for trait in (0, 1):
        for offspring in (0, 1):
            joint[trait, offspring] = sum(
                F(1, 2)
                * (propensity[u] if trait else 1 - propensity[u])
                * (fitness[u][trait] if offspring else 1 - fitness[u][trait])
                for u in (0, 1)
            )
    effect = sum(F(1, 2) * (row[1] - row[0]) for row in fitness)
    return joint, effect


def brier(joint, predictions):
    return sum(mass * (predictions[trait] - offspring) ** 2
               for (trait, offspring), mass in joint.items())


def main():
    beneficial = ((F(1, 5), F(4, 5)), (F(1, 5), F(4, 5)))
    harmful = ((F(9, 80), F(1, 80)), (F(79, 80), F(71, 80)))
    positive_joint, positive_effect = summarize((F(1, 2), F(1, 2)), beneficial)
    negative_joint, negative_effect = summarize((F(1, 10), F(9, 10)), harmful)
    expected_joint = {(0, 0): F(2, 5), (0, 1): F(1, 5) / 2,
                      (1, 0): F(1, 5) / 2, (1, 1): F(2, 5)}
    assert positive_joint == negative_joint == expected_joint
    assert (positive_effect, negative_effect) == (F(3, 5), -F(1, 10))
    predictions = (F(1, 5), F(4, 5))
    baseline = brier(positive_joint, (F(1, 2), F(1, 2)))
    score = brier(positive_joint, predictions)
    assert score == brier(negative_joint, predictions) == F(4, 25)
    assert baseline == F(1, 4) and score < baseline
    improvement = (baseline - score) / baseline
    print('Identical joint probabilities in both models:')
    for (trait, offspring), mass in sorted(positive_joint.items()):
        print(f'  P(trait={trait}, offspring={offspring}) = {mass}')
    print(f'Observed reproductive probability difference: {float(predictions[1] - predictions[0]):+.2f}')
    print(f'Causal risk differences: beneficial = {float(positive_effect):+.2f}, harmful = {float(negative_effect):+.2f}')
    print(f'Brier loss in either model: {float(score):.2f} vs baseline {float(baseline):.2f}, a {float(improvement):.0%} reduction')


if __name__ == '__main__':
    main()
