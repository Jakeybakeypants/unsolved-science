from fractions import Fraction as F
from itertools import product


def history_probability(population, history):
    hits = sum(history)
    misses = len(history) - hits
    return sum(weight * p ** hits * (1 - p) ** misses for weight, p in population)


one_off_mixture = [(F(1, 2), F(0)), (F(1, 2), F(1, 2))]
all_repeaters = [(F(4, 5), F(1, 8)), (F(1, 5), F(3, 4))]
assert all(sum(weight for weight, p in pop) == 1 for pop in (one_off_mixture, all_repeaters))
fractions = [sum(weight for weight, p in pop if p == 0) for pop in (one_off_mixture, all_repeaters)]
assert fractions == [F(1, 2), F(0)]
print(f'One-off fractions among discovered sources: {fractions[0]} versus {fractions[1]}')
for history in product((0, 1), repeat=2):
    a = history_probability(one_off_mixture, history)
    b = history_probability(all_repeaters, history)
    print(f'Two-window history {history}: {a} versus {b}; difference {a - b}')
    assert a == b

a = history_probability(one_off_mixture, (1, 1, 1))
b = history_probability(all_repeaters, (1, 1, 1))
assert b - a == F(3, 128)
print(f'Three-window all-hit probability: {a} versus {b}; difference {b - a}')

# Couple cohort membership and all unchanged burst processes between models.
# Replace the silent half with positive-rate repeaters having this hourly hit probability.
# Even full time-stamped follow-up records can differ only if an added burst occurs.
sources = 10000
hours_per_source = 1000
hourly_hit = F(1, 10 ** 10)
tv_bound = sources * F(1, 2) * hours_per_source * hourly_hit
assert tv_bound == F(1, 2000)
print(f'Finite-survey total variation upper bound: {tv_bound} for a one-off fraction change of 1/2')
