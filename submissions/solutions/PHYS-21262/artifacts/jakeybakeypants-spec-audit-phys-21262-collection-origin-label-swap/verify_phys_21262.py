from fractions import Fraction
from random import Random


def accuracy(predicted, truth):
    assert len(predicted) == len(truth) and truth
    return Fraction(sum(p == y for p, y in zip(predicted, truth)), len(truth))


rng = Random(21262)
sites = [0, 1] * 500
rng.shuffle(sites)
# Use balanced reference and test sets, with no specimen shared between them.
reference_indices = {site: [] for site in (0, 1)}
for specimen, site in enumerate(sites):
    if len(reference_indices[site]) < 100:
        reference_indices[site].append(specimen)
reference = set(reference_indices[0] + reference_indices[1])


def make_world(transfer_test_specimens):
    observations = []
    test_origins = []
    for specimen, site in enumerate(sites):
        origin = 1 - site if transfer_test_specimens and specimen not in reference else site
        observations.append((specimen, site, origin if specimen in reference else None))
        if specimen not in reference:
            test_origins.append(origin)
    return observations, test_origins


observed_a, origin_a = make_world(False)
observed_b, origin_b = make_world(True)
assert observed_a == observed_b
collection = [site for _, site, known_origin in observed_a if known_origin is None]
assert len(collection) == 800
assert all(a + b == 1 for a, b in zip(origin_a, origin_b))
constant = [0] * len(collection)
print(f'Identical observable rows in both worlds: {len(observed_a)}')
print(f'Identical documented reference origins: {len(reference)}')
print(f'Conflicting held-out origins: {sum(a != b for a, b in zip(origin_a, origin_b))}/{len(collection)}')
print(f'Constant baseline on collection labels: {float(accuracy(constant, collection)):.1%}')
print(f'Collection-site predictor on collection labels: {float(accuracy(collection, collection)):.1%}')
proxy_scores = [accuracy(collection, truth) for truth in (origin_a, origin_b)]
assert accuracy(constant, collection) == Fraction(1, 2)
assert accuracy(collection, collection) == 1
assert proxy_scores == [1, 0]
print(f'Identical predictor on true origin in worlds A and B: {float(proxy_scores[0]):.1%}, {float(proxy_scores[1]):.1%}')
# For every row, either binary prediction is correct in exactly one world.
assert all(sum(int(p == y) for y in (a, b)) == 1 for a, b in zip(origin_a, origin_b) for p in (0, 1))
for predicted in (constant, collection, [rng.randrange(2) for _ in collection]):
    assert accuracy(predicted, origin_a) + accuracy(predicted, origin_b) == 1
print('Sharp worst-case origin-accuracy bound from these observations: 50.0% (attained by the constant predictor).')