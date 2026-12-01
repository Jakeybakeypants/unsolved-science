from fractions import Fraction as F


def observed_joint(treatment_by_severity, symptom_by_severity):
    joint = {}
    for treated in (0, 1):
        for symptomatic in (0, 1):
            probability = F(0)
            for severity, treatment_probability in enumerate(treatment_by_severity):
                assignment = treatment_probability if treated else 1 - treatment_probability
                symptom_risk = symptom_by_severity[severity][treated]
                outcome = symptom_risk if symptomatic else 1 - symptom_risk
                probability += F(1, 2) * assignment * outcome
            joint[treated, symptomatic] = probability
    return joint


def intervention_effect(symptom_by_severity):
    return sum(F(1, 2) * (treated - untreated) for untreated, treated in symptom_by_severity)


def main():
    benefit_risks = ((F(7, 10), F(3, 10)),) * 2
    harm_risks = ((F(11, 80), F(19, 80)), (F(61, 80), F(69, 80)))
    benefit_joint = observed_joint((F(1, 2), F(1, 2)), benefit_risks)
    harm_joint = observed_joint((F(9, 10), F(1, 10)), harm_risks)
    distance = sum(abs(benefit_joint[key] - harm_joint[key]) for key in benefit_joint) / 2
    observed_difference = (
        benefit_joint[1, 1] / (benefit_joint[1, 0] + benefit_joint[1, 1])
        - benefit_joint[0, 1] / (benefit_joint[0, 0] + benefit_joint[0, 1])
    )
    benefit_effect = intervention_effect(benefit_risks)
    harm_effect = intervention_effect(harm_risks)
    point_error_bound = abs(benefit_effect - harm_effect) / 2
    assert distance == 0
    assert observed_difference == benefit_effect == F(-2, 5)
    assert harm_effect == F(1, 10)
    assert point_error_bound == F(1, 4)
    print('Cells (treated, symptomatic):', list(benefit_joint))
    print('Shared joint probabilities:', [str(value) for value in benefit_joint.values()])
    print('Observed joint total variation distance:', distance)
    print(f'Observed symptom-risk difference in both models: {100 * float(observed_difference):+.0f} percentage points')
    print(f'True intervention effects: {100 * float(benefit_effect):+.0f} and {100 * float(harm_effect):+.0f} percentage points')
    print(f'Worst-case absolute error lower bound for a common effect estimate: {100 * float(point_error_bound):.0f} percentage points')
    print('The observed data have the same likelihood under both models at every sample size.')


if __name__ == '__main__':
    main()
