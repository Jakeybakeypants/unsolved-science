from fractions import Fraction as F


def observational_joint(strata):
    return {
        (x, y): sum(
            weight * (p_x if x else 1 - p_x) * (risks[x] if y else 1 - risks[x])
            for weight, p_x, risks in strata
        )
        for x in (0, 1) for y in (0, 1)
    }


def observed_risk(joint, x):
    return joint[x, 1] / (joint[x, 0] + joint[x, 1])


def intervention_difference(strata):
    return sum(weight * (risks[1] - risks[0]) for weight, _, risks in strata)


def main():
    # Synthetic example: X is a binary chemoreceptor phenotype, Y a binary outcome.
    # Each stratum gives its mass, phenotype prevalence, and two outcome risks.
    model_b = (
        (F(1, 2), F(1, 5), (F(2, 1000), F(1, 1000))),
        (F(1, 2), F(4, 5), (F(10, 1000), F(9, 1000))),
    )
    joint_b = observational_joint(model_b)
    model_a = ((F(1), F(1, 2), tuple(observed_risk(joint_b, x) for x in (0, 1))),)
    joint_a = observational_joint(model_a)
    delta_a = intervention_difference(model_a)
    delta_b = intervention_difference(model_b)
    assert sum(joint_a.values()) == 1 and min(joint_a.values()) > 0
    assert joint_a == joint_b
    assert delta_a == F(19, 5000) and delta_b == -F(1, 1000)
    print('Synthetic observational cells (X, Y):', joint_a)
    print('Maximum absolute observational cell gap:', max(abs(joint_a[k] - joint_b[k]) for k in joint_a))
    for x in (0, 1):
        print(f'Both models: P(Y=1 | X={x}) = {float(observed_risk(joint_a, x)):.4%}')
    print(f'Model A intervention risk difference: {1000 * float(delta_a):+.1f} per 1000')
    print(f'Model B intervention risk difference: {1000 * float(delta_b):+.1f} per 1000')
    print('Every observational dataset of X and Y has the same likelihood under both models.')


if __name__ == '__main__':
    main()
