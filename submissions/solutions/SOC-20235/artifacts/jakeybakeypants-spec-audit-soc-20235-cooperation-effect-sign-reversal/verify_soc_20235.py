from fractions import Fraction as F


def observed_and_interventional(propensity, risks):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    intervention = [F(0), F(0)]
    for u, p in enumerate(propensity):
        for a, weight in enumerate((1 - p, p)):
            risk = risks[u][a]
            joint[a, 1] += weight * risk / 2
            joint[a, 0] += weight * (1 - risk) / 2
            intervention[a] += risk / 2
    return joint, intervention


def main():
    positive = observed_and_interventional(
        (F(1, 2), F(1, 2)),
        ((F(8, 25), F(29, 50)), (F(8, 25), F(29, 50))),
    )
    negative = observed_and_interventional(
        (F(1, 5), F(4, 5)),
        ((F(1, 5), F(1, 10)), (F(4, 5), F(7, 10))),
    )
    joint, first = positive
    other_joint, second = negative
    assert joint == other_joint and all(p > 0 for p in joint.values())
    total_variation = sum(abs(joint[k] - other_joint[k]) for k in joint) / 2
    risk = [joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1)]
    observational_gap = risk[1] - risk[0]
    effect_positive = first[1] - first[0]
    effect_negative = second[1] - second[0]
    assert total_variation == 0
    assert observational_gap == effect_positive == F(13, 50)
    assert effect_negative == -F(1, 10)
    print('A: cooperation policy; Y: program meets its target')
    print('Shared observational probabilities:')
    for (a, y), mass in joint.items():
        print(f'  P(A={a}, Y={y}) = {float(mass):.2f}')
    print(f'Total variation distance: {total_variation}')
    print(f'Observed success gap: {float(observational_gap):+.2%}')
    for label, rates in (('Random assignment', first), ('Readiness confounding', second)):
        effect = rates[1] - rates[0]
        preferred = int(effect > 0)
        print(f'{label}: P(Y=1 | do(A=0))={float(rates[0]):.2f}, P(Y=1 | do(A=1))={float(rates[1]):.2f}, effect={float(effect):+.2%}, preferred A={preferred}')
    print('Identical observational fit, opposite policy rankings.')


if __name__ == '__main__':
    main()
