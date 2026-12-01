from collections import Counter
from fractions import Fraction

# Each row gives exposure, outcome without exposure, outcome with exposure,
# and the number of local initiatives of that type.
worlds = {
    'Positive effect': [(1, 0, 1, 80), (1, 0, 0, 20), (0, 1, 1, 20), (0, 0, 1, 80)],
    'Negative effect': [(1, 1, 1, 80), (1, 1, 0, 20), (0, 1, 0, 20), (0, 0, 0, 80)],
}


def observed_table(population):
    table = Counter()
    for exposure, without, with_exposure, count in population:
        observed = (without, with_exposure)[exposure]
        table[exposure, observed] += count
    return table


def observed_rate(table, exposure):
    successes = table[exposure, 1]
    return Fraction(successes, successes + table[exposure, 0])


def average_effect(population):
    return Fraction(
        sum((with_exposure - without) * count for _, without, with_exposure, count in population),
        sum(count for _, _, _, count in population),
    )


tables = [observed_table(population) for population in worlds.values()]
assert tables[0] == tables[1]
assert tables[0] == {(1, 1): 80, (1, 0): 20, (0, 1): 20, (0, 0): 80}
exposed = observed_rate(tables[0], 1)
unexposed = observed_rate(tables[0], 0)
assert exposed - unexposed == Fraction(3, 5)
effects = [average_effect(population) for population in worlds.values()]
assert effects == [Fraction(4, 5), Fraction(-1, 5)]
print(f'Identical observed change-oriented response rates: {exposed:.0%} exposed, {unexposed:.0%} unexposed')
print(f'Identical observed difference: {100 * (exposed - unexposed):+.0f} percentage points')
for label, effect in zip(worlds, effects):
    print(f'{label}: true average causal effect {100 * effect:+.0f} percentage points')
