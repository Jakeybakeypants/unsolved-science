from fractions import Fraction as F


def joint_distribution(model, assigned=None):
    table = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for latent in (0, 1):
        for flip, probability in ((0, F(3, 4)), (1, F(1, 4))):
            if model == 'causal':
                exposure = latent if assigned is None else assigned
                outcome = exposure ^ flip
            else:
                exposure = latent ^ flip if assigned is None else assigned
                outcome = latent
            table[exposure, outcome] += probability / 2
    return table


def risk(table):
    return sum(probability for (_, outcome), probability in table.items() if outcome)


def observational_brier(table):
    predictions = {
        exposure: table[exposure, 1] / (table[exposure, 0] + table[exposure, 1])
        for exposure in (0, 1)
    }
    return sum(weight * (predictions[exposure] - outcome) ** 2
               for (exposure, outcome), weight in table.items())


def main():
    causal = joint_distribution('causal')
    confounded = joint_distribution('confounded')
    assert causal == confounded
    assert all(cell > 0 for cell in causal.values())
    print('Shared observational distribution (exposure, symptom):',
          {cell: str(weight) for cell, weight in causal.items()})
    association = causal[1, 1] / F(1, 2) - causal[0, 1] / F(1, 2)
    assert association == F(1, 2)
    print('Shared observational risk difference:', association)
    print('Shared population Brier score:', observational_brier(causal))
    effects = []
    for model in ('causal', 'confounded'):
        risk_zero = risk(joint_distribution(model, assigned=0))
        risk_one = risk(joint_distribution(model, assigned=1))
        effect = risk_one - risk_zero
        effects.append(effect)
        print(f'{model}: assigned risks {risk_zero}, {risk_one}; causal risk difference {effect}')
    assert effects == [F(1, 2), F(0)]
    print('Causal effect disagreement despite identical observational evidence:', effects[0] - effects[1])


if __name__ == '__main__':
    main()
