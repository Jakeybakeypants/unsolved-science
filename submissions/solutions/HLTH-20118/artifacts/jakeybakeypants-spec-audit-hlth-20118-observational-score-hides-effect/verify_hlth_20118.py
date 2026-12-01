from fractions import Fraction as F
from itertools import product

# A indicates outsourcing exposure and Y indicates occupational injury.
# U is an unobserved binary worker risk stratum with equal prevalence.
EXPOSURE = (F(1, 4), F(3, 4))
WORLDS = {
    'harmful': ((F(1, 4), F(3, 8)), (F(1, 4), F(3, 8))),
    'protective': ((F(1, 8), F(0)), (F(5, 8), F(1, 2))),
}


def observed_joint(risks):
    joint = {}
    for a, y in product(range(2), repeat=2):
        mass = F(0)
        for u, exposure in enumerate(EXPOSURE):
            treatment_mass = exposure if a else 1 - exposure
            risk = risks[u][a]
            outcome_mass = risk if y else 1 - risk
            mass += treatment_mass * outcome_mass / 2
        joint[a, y] = mass
    return joint


def brier(joint, predictions):
    return sum(mass * (predictions[a] - y) ** 2 for (a, y), mass in joint.items())


def main():
    reference_joint = observed_joint(WORLDS['harmful'])
    pooled_risk = sum(mass * y for (a, y), mass in reference_joint.items())
    predictions = tuple(
        reference_joint[a, 1] / (reference_joint[a, 0] + reference_joint[a, 1])
        for a in range(2)
    )
    print('Observed injury risks by exposure:', *(str(p) for p in predictions))
    print(f'Observational risk difference: {float(predictions[1] - predictions[0]):+.1%}')
    effects = []
    for name, risks in WORLDS.items():
        joint = observed_joint(risks)
        assert joint == reference_joint
        baseline_loss = brier(joint, (pooled_risk, pooled_risk))
        candidate_loss = brier(joint, predictions)
        gain = baseline_loss - candidate_loss
        effect = sum(risk_exposed - risk_unexposed for risk_unexposed, risk_exposed in risks) / 2
        effects.append(effect)
        assert gain == F(1, 256)
        print(f'{name}: baseline Brier={float(baseline_loss):.8f}, candidate Brier={float(candidate_loss):.8f}, gain={gain}, causal risk difference={float(effect):+.1%}')
    assert effects == [F(1, 8), F(-1, 8)]


if __name__ == '__main__':
    main()
