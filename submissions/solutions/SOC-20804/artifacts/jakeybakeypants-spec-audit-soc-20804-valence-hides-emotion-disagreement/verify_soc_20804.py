from collections import Counter
from fractions import Fraction

EMOTIONS = ('enjoyment', 'pride', 'anxiety', 'boredom')
OPPOSITE_LABEL = dict(zip(EMOTIONS, ('pride', 'enjoyment', 'boredom', 'anxiety')))
VALENCE = dict(zip(EMOTIONS, ('positive', 'positive', 'negative', 'negative')))


def agreement(left, right):
    n = len(left)
    counts_left, counts_right = Counter(left), Counter(right)
    observed = Fraction(sum(a == b for a, b in zip(left, right)), n)
    expected = Fraction(sum(counts_left[k] * counts_right[k] for k in counts_left), n * n)
    return observed, (observed - expected) / (1 - expected)


closed = EMOTIONS * 100
closed_valence = tuple(VALENCE[e] for e in closed)
reference_valence = Counter(zip(closed_valence, closed_valence))
print('400 synthetic paired records; the closed-form labels stay fixed')
for swapped in (0, 25, 50, 75, 100):
    opened = tuple(OPPOSITE_LABEL[e] if i // 4 < swapped else e for i, e in enumerate(closed))
    open_valence = tuple(VALENCE[e] for e in opened)
    assert Counter(opened) == Counter(closed)
    assert Counter(zip(closed_valence, open_valence)) == reference_valence
    valence_agreement, valence_kappa = agreement(closed_valence, open_valence)
    emotion_agreement, emotion_kappa = agreement(closed, opened)
    assert valence_agreement == valence_kappa == 1
    assert emotion_agreement == Fraction(100 - swapped, 100)
    assert emotion_kappa == (emotion_agreement - Fraction(1, 4)) / Fraction(3, 4)
    print(f'Swapped blocks: {swapped:3d}/100 | valence agreement: {valence_agreement} | valence kappa: {valence_kappa} | exact emotion agreement: {emotion_agreement} | emotion kappa: {emotion_kappa}')
print('Identical per-format emotion marginals and paired valence tables conceal 100% versus 0% exact emotion agreement.')
