from collections import Counter
from fractions import Fraction


def observed_counts(world):
    return Counter((action, outcomes[action]) for action, *outcomes in world)


def intervention_effect(world):
    return Fraction(sum(y1 - y0 for _, y0, y1 in world), len(world))


def brier(counts, predictions):
    loss = sum(n * (predictions[action] - outcome) ** 2
               for (action, outcome), n in counts.items())
    return loss / sum(counts.values())


# Each tuple gives observed action, outcome without action, outcome with action.
# A successful outcome means a biodiversity target was met.
benefit = [(0, 1, 1), (1, 1, 1)] + [(0, 0, 1), (1, 0, 1)] * 2 + [(0, 0, 0), (1, 0, 0)]
harm = [(0, 1, 0), (1, 1, 0)] + [(0, 0, 0), (1, 1, 1)] * 3

counts = observed_counts(benefit)
assert counts == observed_counts(harm)
predictor = {0: Fraction(1, 4), 1: Fraction(3, 4)}
baseline = {0: Fraction(1, 2), 1: Fraction(1, 2)}
score = brier(counts, predictor)
baseline_score = brier(counts, baseline)
assert score == Fraction(3, 16) and baseline_score == Fraction(1, 4)
assert (intervention_effect(benefit), intervention_effect(harm)) == (Fraction(1, 2), Fraction(-1, 4))

print('Identical observed counts (action, target met):', sorted(counts.items()))
print(f'Brier loss in both worlds: {float(score):.4f} versus baseline {float(baseline_score):.4f}')
print(f'Relative loss reduction in both worlds: {1 - score / baseline_score:.0%}')
print(f'Average intervention effect in the benefit world: {float(intervention_effect(benefit)):+.2f}')
print(f'Average intervention effect in the harm world: {float(intervention_effect(harm)):+.2f}')