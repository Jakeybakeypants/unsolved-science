from fractions import Fraction as F


def observed_joint(strata):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for share, propensity, risk_control, risk_treated in strata:
        for a, probability, risk in (
            (0, 1 - propensity, risk_control),
            (1, propensity, risk_treated),
        ):
            joint[a, 0] += share * probability * (1 - risk)
            joint[a, 1] += share * probability * risk
    return joint


def causal_effect(strata):
    return sum(share * (risk_treated - risk_control)
               for share, _, risk_control, risk_treated in strata)


def main():
    # A is adoption of a care-ethics program. Y is a community outcome.
    # Each row holds population share, adoption propensity, and risks under A=0 and A=1.
    beneficial = [(F(1), F(1, 2), F(7, 32), F(23, 32))]
    harmful = [
        (F(1, 2), F(1, 8), F(1, 8), F(1, 16)),
        (F(1, 2), F(7, 8), F(7, 8), F(13, 16)),
    ]
    joint = observed_joint(beneficial)
    assert joint == observed_joint(harmful)
    risks = {a: joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1)}
    observed_gap = risks[1] - risks[0]
    prevalence = joint[0, 1] + joint[1, 1]
    constant_brier = prevalence * (1 - prevalence)
    adoption_brier = sum(mass * (risks[a] - y) ** 2 for (a, y), mass in joint.items())
    improvement = constant_brier - adoption_brier
    assert observed_gap == causal_effect(beneficial) == F(1, 2)
    assert causal_effect(harmful) == -F(1, 16)
    assert improvement == F(1, 16)
    print('Identical observable probabilities for (adoption, outcome):',
          {pair: str(mass) for pair, mass in joint.items()})
    print(f'Observed adopter advantage in both models: {100 * float(observed_gap):+.2f} percentage points')
    print(f'Population Brier score in both models: {float(constant_brier):.6f} to {float(adoption_brier):.6f}')
    print(f'Effect of assigning adoption in the beneficial model: {100 * float(causal_effect(beneficial)):+.2f} percentage points')
    print(f'Effect of assigning adoption in the harmful model: {100 * float(causal_effect(harmful)):+.2f} percentage points')


if __name__ == '__main__':
    main()
