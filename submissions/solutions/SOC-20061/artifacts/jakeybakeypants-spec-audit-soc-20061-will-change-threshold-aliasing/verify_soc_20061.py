from fractions import Fraction as F
from itertools import product
from math import prod

ITEMS = (-1, 0, 1)
PEOPLE = (-1, 1)
PATTERNS = tuple(product((0, 1), repeat=6))


def success(theta, difficulty):
    odds = F(2) ** (theta - difficulty)
    return odds / (1 + odds)


def response_law(change, threshold_shift):
    law = dict.fromkeys(PATTERNS, F(0))
    for baseline in PEOPLE:
        probabilities = [
            success(baseline + change * wave, item + threshold_shift * wave)
            for wave in (0, 1) for item in ITEMS
        ]
        for bits in PATTERNS:
            law[bits] += prod(p if bit else 1 - p for bit, p in zip(bits, probabilities)) / len(PEOPLE)
    assert sum(law.values()) == 1
    return law


rising = response_law(change=1, threshold_shift=0)
falling = response_law(change=-1, threshold_shift=-2)
tv = sum(abs(rising[bits] - falling[bits]) for bits in PATTERNS) / 2
assert tv == 0


def score_gain(law):
    return sum(p * (sum(bits[3:]) - sum(bits[:3])) for bits, p in law.items())


def invariant_anchor_at_followup(change):
    return sum(success(baseline + change, 0) for baseline in PEOPLE) / len(PEOPLE)


gain = score_gain(rising)
assert gain == score_gain(falling) == F(77, 180)
anchor_up = invariant_anchor_at_followup(1)
anchor_down = invariant_anchor_at_followup(-1)
assert anchor_up - anchor_down == F(3, 10)
print(f'Full paired response law: {len(PATTERNS)} patterns, exact total variation = {tv}')
print(f'Expected observed score gain in both models: {gain} items out of 3')
print('Mean latent change on the shared baseline scale: +1 versus -1')
print(f'If an invariant anchor is added, follow-up success is {anchor_up} versus {anchor_down}')
