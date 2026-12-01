from fractions import Fraction as F


def observed_joint(strata):
    joint = {}
    for sleep in (0, 1):
        for obesity in (0, 1):
            probability = F(0)
            for weight, short_sleep_risk, obesity_risks in strata:
                sleep_probability = short_sleep_risk if sleep else 1 - short_sleep_risk
                obesity_risk = obesity_risks[sleep]
                obesity_probability = obesity_risk if obesity else 1 - obesity_risk
                probability += weight * sleep_probability * obesity_probability
            joint[sleep, obesity] = probability
    return joint


def causal_risk_difference(strata):
    return sum(weight * (risks[1] - risks[0]) for weight, _, risks in strata)


def main():
    randomized = [(F(1), F(1, 2), (F(1, 5), F(4, 5)))]
    confounded = [
        (F(1, 2), F(1, 10), (F(3, 25), F(2, 25))),
        (F(1, 2), F(9, 10), (F(23, 25), F(22, 25))),
    ]
    first = observed_joint(randomized)
    second = observed_joint(confounded)
    expected = {(0, 0): F(2, 5), (0, 1): F(1, 10), (1, 0): F(1, 10), (1, 1): F(2, 5)}
    assert first == second == expected
    observed_difference = first[1, 1] / (first[1, 0] + first[1, 1]) - first[0, 1] / (first[0, 0] + first[0, 1])
    predictive_accuracy = first[0, 0] + first[1, 1]
    positive_effect = causal_risk_difference(randomized)
    negative_effect = causal_risk_difference(confounded)
    assert observed_difference == F(3, 5)
    assert predictive_accuracy == F(4, 5)
    assert positive_effect == F(3, 5) and negative_effect == F(-1, 25)
    print('Both models yield identical observed probabilities:')
    for (sleep, obesity), probability in first.items():
        print(f'  short_sleep={sleep}, obesity={obesity}: {probability}')
    print(f'Observed obesity risk difference in both models: {float(observed_difference):+.0%}')
    print(f'Accuracy when predicting obesity with the short-sleep indicator: {float(predictive_accuracy):.0%}')
    print(f'Interventional obesity risk difference in randomized model: {float(positive_effect):+.0%}')
    print(f'Interventional obesity risk difference in confounded model: {float(negative_effect):+.0%}')


if __name__ == '__main__':
    main()
