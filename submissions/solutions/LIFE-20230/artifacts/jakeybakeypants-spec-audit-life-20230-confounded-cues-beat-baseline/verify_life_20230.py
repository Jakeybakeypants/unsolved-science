from fractions import Fraction as F
from itertools import product


def cue_probability(cue):
    return F(1 + 8 * cue, 10)


def prototype_model(p, g):
    return cue_probability(p)


def pragmatics_model(p, g):
    return cue_probability(g)


def baseline(p, g):
    return F(1, 2)


def brier(predict, world, cells):
    total = F(0)
    for p, g in cells:
        positives = 10 * world(p, g)
        assert positives.denominator == 1
        predictions = predict(p, g)
        for i in range(10):
            observed = int(i < int(positives))
            total += (predictions - observed) ** 2
    return total / (10 * len(cells))


public_cells = [(0, 0), (1, 1)]
factorial_cells = list(product(range(2), repeat=2))
disagreement_cells = [(0, 1), (1, 0)]
models = [prototype_model, pragmatics_model, baseline]
worlds = [('prototype', prototype_model), ('pragmatics', pragmatics_model)]

assert all(prototype_model(*cell) == pragmatics_model(*cell) for cell in public_cells)
assert all(abs(prototype_model(*cell) - pragmatics_model(*cell)) == F(4, 5) for cell in disagreement_cells)
print('Synthetic specification counterexample, not a run of the pending adapter')
print('World / evaluation cells: prototype model, pragmatics model, constant baseline (Brier; lower is better)')
for index, (name, world) in enumerate(worlds):
    for split, cells in [('public', public_cells), ('factorial', factorial_cells), ('disagreement', disagreement_cells)]:
        scores = [brier(model, world, cells) for model in models]
        print(f'{name:10s} / {split:12s}: ' + ', '.join(f'{float(s):.2f}' for s in scores))
        assert scores[2] == F(25, 100)
        assert scores[index] == F(9, 100)
        if split == 'public':
            assert scores[0] == scores[1] < scores[2]
        else:
            assert scores[1 - index] == {'factorial': F(41, 100), 'disagreement': F(73, 100)}[split] > scores[2]
print('Both models beat baseline by 0.16 on the public cells in either world.')
print('On disagreement cells, their predicted approval probabilities differ by 0.80.')
