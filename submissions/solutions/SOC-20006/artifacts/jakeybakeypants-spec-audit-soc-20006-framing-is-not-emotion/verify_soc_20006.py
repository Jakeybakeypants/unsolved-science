from collections import Counter
from fractions import Fraction
from itertools import product


def recall(model, z, u, emotion, draw):
    if model == 'positive':
        threshold = 35 + 10 * emotion
    else:
        threshold = 55 - 10 * emotion + 20 * z + 20 * u
    assert 0 <= threshold <= 100
    return int(draw < threshold)


def observed_counts(model):
    counts = Counter()
    for z, u, draw in product(range(2), range(-1, 2), range(100)):
        emotion = 1 + z + u
        counts[z, emotion, recall(model, z, u, emotion, draw)] += 1
    return counts


def arm_mean(counts, arm, outcome_index):
    rows = [(row, n) for row, n in counts.items() if row[0] == arm]
    return Fraction(sum(row[outcome_index] * n for row, n in rows),
                    sum(n for row, n in rows))


def emotion_intervention_mean(model, level):
    outcomes = [recall(model, z, u, level, draw)
                for z, u, draw in product(range(2), range(-1, 2), range(100))]
    return Fraction(sum(outcomes), len(outcomes))


positive = observed_counts('positive')
negative = observed_counts('negative')
assert positive == negative
assert sum(positive.values()) == 600
first_stage = arm_mean(positive, 1, 1) - arm_mean(positive, 0, 1)
framing_effect = arm_mean(positive, 1, 2) - arm_mean(positive, 0, 2)
positive_effect = emotion_intervention_mean('positive', 2) - emotion_intervention_mean('positive', 1)
negative_effect = emotion_intervention_mean('negative', 2) - emotion_intervention_mean('negative', 1)
assert first_stage == 1
assert framing_effect == Fraction(1, 10)
assert positive_effect == Fraction(1, 10)
assert negative_effect == Fraction(-1, 10)
print('Randomized-framing data: identical exact joint distributions over assignment, emotion, and recall')
print(f'Maximum joint cell count difference: {max(abs(positive[k] - negative[k]) for k in positive.keys() | negative.keys())}')
print(f'Randomized framing effect on emotion: {float(first_stage):+.1f} scale units')
print(f'Randomized framing effect on recall: {float(100 * framing_effect):+.1f} percentage points')
print(f'Effect of setting emotion to 2 rather than 1, positive model: {float(100 * positive_effect):+.1f} percentage points')
print(f'Effect of setting emotion to 2 rather than 1, negative model: {float(100 * negative_effect):+.1f} percentage points')
