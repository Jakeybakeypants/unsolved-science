from fractions import Fraction as F
from itertools import product

# Synthetic randomized assay, not empirical decapod data.
# Each arm has 20 equiprobable response states.
arms = list(product((0, 1), repeat=2))


def outcome(capacity, injury, block, state):
    spontaneous = state < 2
    added = injury == 1 and 2 <= state < (4 if block else 16)
    experienced_aversion = capacity == 1 and added
    nonconscious_response = capacity == 0 and added
    return int(spontaneous or experienced_aversion or nonconscious_response)


def observable_law(capacity):
    return {
        (i, b, y): F(sum(outcome(capacity, i, b, u) == y for u in range(20)), 80)
        for i, b in arms for y in (0, 1)
    }


nonconscious = observable_law(0)
sentient = observable_law(1)
tv = sum(abs(nonconscious[k] - sentient[k]) for k in sentient) / 2
prediction = {(i, b): 4 * sentient[i, b, 1] for i, b in arms}
constant = sum(prediction.values()) / 4


def brier(law, forecast):
    return sum(weight * (forecast[i, b] - y) ** 2 for (i, b, y), weight in law.items())


baseline = {arm: constant for arm in arms}
base_score = brier(nonconscious, baseline)
proxy_score = brier(nonconscious, prediction)
interaction = (prediction[1, 0] - prediction[0, 0]) - (prediction[1, 1] - prediction[0, 1])
assert tv == 0
assert interaction == F(3, 5)
assert base_score == F(21, 100) and proxy_score == F(1, 8)
assert brier(sentient, prediction) == proxy_score
print('Response probabilities by (injury, block):', {arm: str(p) for arm, p in prediction.items()})
print('Injury-by-block interaction:', float(interaction))
print('Observable total variation:', float(tv), '| latent capacity prevalence gap:', 1)
print(f'Exact expected Brier score in the nonconscious model: {float(base_score):.3f} -> {float(proxy_score):.3f}; improvement {float(base_score - proxy_score):.3f}')
print('The same forecast has the same expected score in the sentient model.')
