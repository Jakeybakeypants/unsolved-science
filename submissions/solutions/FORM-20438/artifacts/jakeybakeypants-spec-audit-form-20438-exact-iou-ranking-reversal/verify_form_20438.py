from fractions import Fraction


def make_scene(points_per_class):
    truth = [label for label in (0, 1) for _ in range(points_per_class)]
    model_b = [1 - label if i % 10 == 0 else label for i, label in enumerate(truth)]
    return truth, model_b


def confusion(truth, prediction):
    counts = [0] * 4
    for actual, predicted in zip(truth, prediction, strict=True):
        counts[2 * actual + predicted] += 1
    return counts


def miou(counts):
    t0, e01, e10, t1 = counts
    errors = e01 + e10
    return (Fraction(t0, t0 + errors) + Fraction(t1, t1 + errors)) / 2


def scores(tables):
    pooled = miou([sum(column) for column in zip(*tables, strict=True)])
    per_scene = [miou(table) for table in tables]
    return pooled, sum(per_scene) / len(per_scene), per_scene


large, b_large = make_scene(1000)
small, b_small = make_scene(10)
a = scores([confusion(large, large), confusion(small, [1 - label for label in small])])
b = scores([confusion(large, b_large), confusion(small, b_small)])
assert a == (Fraction(50, 51), Fraction(1, 2), [Fraction(1), Fraction(0)])
assert b == (Fraction(9, 11), Fraction(9, 11), [Fraction(9, 11), Fraction(9, 11)])
assert a[0] > b[0] and a[1] < b[1]
print('Two scenes: 2000 and 20 points, with both classes balanced in each.')
for name, (pooled, scene_mean, per_scene) in [('A', a), ('B', b)]:
    print(f'{name}: large={per_scene[0]}, small={per_scene[1]}, pooled={pooled}, equal-scene={scene_mean}')
print(f'Exact A minus B: pooled={a[0] - b[0]}, equal-scene={a[1] - b[1]}')
print('Ranking reverses without changing predictions, labels, classes, or arithmetic.')
