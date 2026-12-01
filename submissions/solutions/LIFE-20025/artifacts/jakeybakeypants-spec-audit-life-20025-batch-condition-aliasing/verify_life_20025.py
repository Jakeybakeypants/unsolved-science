from fractions import Fraction
from itertools import product


def expression(condition, batch, residual, effects):
    condition_effect, batch_effect = effects
    return 8 + condition_effect * condition + batch_effect * batch + residual


def contrast(rows):
    means = []
    for group in (0, 1):
        values = [value for condition, batch, value in rows if condition == group]
        means.append(Fraction(sum(values), len(values)))
    return means[1] - means[0]


def main():
    biological = (2, 0)
    batch_only = (0, 2)
    offsets = (-1, 0, 1, -1, 0, 1)
    design = [(group, group, offset) for group in (0, 1) for offset in offsets]
    biological_rows = [(c, b, expression(c, b, e, biological)) for c, b, e in design]
    batch_rows = [(c, b, expression(c, b, e, batch_only)) for c, b, e in design]
    assert biological_rows == batch_rows
    pooled = contrast(batch_rows)
    assert pooled == 2
    null_scores = [c - b for c, b, _ in design]
    rank = 2
    assert set(null_scores) == {0}
    assert len({c for c, _, _ in design}) == 2
    print(f'Identical labeled observations in both models: {len(design)}/{len(design)}')
    print(f'Design rank = {rank}/3: intercept and condition vary independently, and condition equals batch')
    print(f'Pooled condition contrast: {pooled} log2 units ({2 ** int(pooled)}-fold) in both models')

    crossed = list(product((0, 1), repeat=2))
    expected = ((biological, 2), (batch_only, 0))
    for effects, target in expected:
        means = {(c, b): expression(c, b, 0, effects) for c, b in crossed}
        differences = tuple(means[1, b] - means[0, b] for b in (0, 1))
        assert differences == (target, target)
        print(f'Crossed design for condition coefficient {target}: within-batch contrasts {differences[0]:+d}, {differences[1]:+d} log2 units')


if __name__ == '__main__':
    main()
