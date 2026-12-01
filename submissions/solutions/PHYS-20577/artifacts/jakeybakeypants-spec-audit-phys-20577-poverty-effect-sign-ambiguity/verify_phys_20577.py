from collections import Counter
from fractions import Fraction
from itertools import product


def observable_distribution(risk_thresholds):
    counts = Counter()
    for site_type, poverty_draw, ecology_draw in product(range(2), range(4), range(16)):
        poverty = int(poverty_draw < (1, 3)[site_type])
        degradation = int(ecology_draw < risk_thresholds[poverty][site_type])
        counts[poverty, degradation] += 1
    total = sum(counts.values())
    return {key: Fraction(counts[key], total) for key in product(range(2), repeat=2)}


def intervention_risk(risk_thresholds, poverty):
    return Fraction(sum(risk_thresholds[poverty]), 32)


def brier_score(distribution, forecast):
    return sum(probability * (forecast[poverty] - degradation) ** 2
               for (poverty, degradation), probability in distribution.items())


def main():
    models = {
        'Model A': ((6, 6), (10, 10)),
        'Model B': ((3, 15), (1, 13)),
    }
    observed = {name: observable_distribution(thresholds) for name, thresholds in models.items()}
    assert observed['Model A'] == observed['Model B']
    joint = observed['Model A']
    forecast = tuple(joint[p, 1] / (joint[p, 0] + joint[p, 1]) for p in range(2))
    baseline = (Fraction(1, 2),) * 2
    baseline_score = brier_score(joint, baseline)
    print('Joint probabilities (poverty, degradation):', ', '.join(f'{key}={value}' for key, value in joint.items()))
    print(f'Observable degradation risks at poverty 0 and 1: {forecast[0]}, {forecast[1]}')
    print(f'Constant baseline Brier score: {baseline_score}')
    effects = []
    for name, thresholds in models.items():
        score = brier_score(observed[name], forecast)
        risk_zero = intervention_risk(thresholds, 0)
        risk_one = intervention_risk(thresholds, 1)
        effect = risk_one - risk_zero
        effects.append(effect)
        print(f'{name}: observational Brier={score}; improvement={baseline_score - score}; '
              f'intervention risks at poverty 0 and 1={risk_zero}, {risk_one}; effect={effect}')
        assert score == Fraction(15, 64) < baseline_score
    assert effects == [Fraction(1, 4), Fraction(-1, 8)]


if __name__ == '__main__':
    main()
