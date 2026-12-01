from fractions import Fraction as F

# Two equally prevalent latent road-condition strata, ordered 0 and 1.
# The same assignment rule applies in both models, with overlap in each stratum.
weights = (F(1, 2), F(1, 2))
maintenance_probability = (F(1, 5), F(4, 5))


def observed_joint(outcome_probabilities):
    joint = {}
    for action in (0, 1):
        for outcome in (0, 1):
            joint[action, outcome] = sum(
                weight
                * (assigned if action else 1 - assigned)
                * (success if outcome else 1 - success)
                for weight, assigned, success in zip(
                    weights, maintenance_probability, outcome_probabilities[action]
                )
            )
    return joint


def policy_success(outcome_probabilities, action):
    return sum(
        weight * success
        for weight, success in zip(weights, outcome_probabilities[action])
    )


def main():
    # Outcome is whether a road segment remains passable at 12 months.
    # Each row gives success probabilities under a fixed maintenance action.
    beneficial = ((F(2, 5), F(2, 5)), (F(3, 5), F(3, 5)))
    harmful = ((F(3, 10), F(4, 5)), (F(1, 5), F(7, 10)))

    joint = observed_joint(beneficial)
    assert joint == observed_joint(harmful)
    assert joint == {(0, 0): F(3, 10), (0, 1): F(1, 5),
                     (1, 0): F(1, 5), (1, 1): F(3, 10)}
    observed_rates = [joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1)]
    observed_difference = observed_rates[1] - observed_rates[0]
    assert observed_difference == F(1, 5)

    print('Identical joint probabilities for (maintenance, passable) in both models:')
    for key, probability in sorted(joint.items()):
        print(f'  {key}: {probability}')
    print(f'Observed maintenance advantage: {float(100 * observed_difference):+.1f} percentage points')

    for label, model, expected in (
        ('Beneficial model', beneficial, F(1, 5)),
        ('Harmful model', harmful, -F(1, 10)),
    ):
        without = policy_success(model, 0)
        with_maintenance = policy_success(model, 1)
        effect = with_maintenance - without
        assert effect == expected
        print(f'{label}: passability moves from {without:.1%} to {with_maintenance:.1%} under maintenance')
        print(f'  Causal effect: {float(100 * effect):+.1f} percentage points')

    print('The observational screening law is identical while the causal policy ranking reverses.')


if __name__ == '__main__':
    main()
