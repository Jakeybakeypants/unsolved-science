from math import isqrt

# Synthetic projected coordinates in metres, not Bulgarian field observations.
# Each block contains two distinct historical names and two modern features.
# The squared coordinate uncertainty bound for each name is 150 m squared.
radius = 150
blocks = 12
records = []
features = []
for k in range(blocks):
    x = 1000 * k
    kind = 'spring' if k % 2 == 0 else 'hamlet'
    records.extend([(f'name-{k}-A', kind, x - 100, 0),
                    (f'name-{k}-B', kind, x + 100, 0)])
    features.extend([(kind, x, -100), (kind, x, 100)])

def distance_squared(record, feature):
    return (record[2] - feature[1]) ** 2 + (record[3] - feature[2]) ** 2

candidates = [tuple(j for j, feature in enumerate(features)
                    if record[1] == feature[0]
                    and distance_squared(record, feature) <= radius ** 2)
              for record in records]
for i, options in enumerate(candidates):
    start = 2 * (i // 2)
    assert options == (start, start + 1)

def assignment(mask):
    return tuple(i ^ ((mask >> (i // 2)) & 1) for i in range(len(records)))

def screen(mapping):
    return (len(set(mapping)),
            sum(j in candidates[i] for i, j in enumerate(mapping)),
            sum(distance_squared(records[i], features[j]) for i, j in enumerate(mapping)))

def correct(mapping, truth):
    return sum(a == b for a, b in zip(mapping, truth, strict=True))

first = assignment(0)
opposite = assignment((1 << blocks) - 1)
truths = {assignment(mask) for mask in range(1 << blocks)}
n = len(records)
expected = (n, n, n * 20000)
assert isqrt(20000) < radius
assert len(truths) == 4096
assert all(screen(mapping) == expected for mapping in truths)
assert correct(first, first) == n and correct(opposite, first) == 0
assert correct(first, opposite) == 0 and correct(opposite, opposite) == n
print(f'{len(truths)} distinct bijections pass the same coordinate-and-type screen.')
print(f'Each covers {n}/{n} features, links {n}/{n} names within tolerance, and costs {expected[2]} square metres in total squared distance.')
print(f'With first assignment as truth: first={correct(first, first)}/{n}, opposite={correct(opposite, first)}/{n}.')
print(f'With opposite assignment as truth: first={correct(first, opposite)}/{n}, opposite={correct(opposite, opposite)}/{n}.')
print('Changing the true identity links does not change any supplied observation.')
