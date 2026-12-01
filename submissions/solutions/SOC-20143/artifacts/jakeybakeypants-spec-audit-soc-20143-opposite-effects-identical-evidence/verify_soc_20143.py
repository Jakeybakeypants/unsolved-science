from collections import Counter
from fractions import Fraction

# Synthetic firms. Each cell is (export entry, observed growth, number of firms).
observed_cells = [(0, 0, 3), (0, 1, 1), (1, 0, 1), (1, 1, 3)]


def complete_population(favorable):
    population = []
    for entry, growth, count in observed_cells:
        if entry == 0:
            outcomes = (growth, int(favorable))
        else:
            outcomes = (int(not favorable), growth)
        population.extend([(entry, *outcomes)] * count)
    return population


def observed_table(population):
    return Counter((entry, (growth_without, growth_with)[entry])
                   for entry, growth_without, growth_with in population)


def growth_rate(table, entry):
    return Fraction(table[entry, 1], table[entry, 0] + table[entry, 1])


def causal_effect(population):
    return Fraction(sum(growth_with - growth_without
                        for _, growth_without, growth_with in population),
                    len(population))


def main():
    favorable = complete_population(True)
    unfavorable = complete_population(False)
    table = observed_table(favorable)
    assert table == observed_table(unfavorable)
    observed_gap = growth_rate(table, 1) - growth_rate(table, 0)
    favorable_effect = causal_effect(favorable)
    unfavorable_effect = causal_effect(unfavorable)
    assert observed_gap == Fraction(1, 2)
    assert favorable_effect == Fraction(3, 4)
    assert unfavorable_effect == Fraction(-1, 4)
    for entry, growth in sorted(table):
        print(f'Entry={entry}, observed growth={growth}: {table[entry, growth]} firms in each population')
    print(f'Observed growth-rate gap in both populations: {100 * observed_gap:+.0f} percentage points')
    print(f'True average causal effect in favorable population: {100 * favorable_effect:+.0f} percentage points')
    print(f'True average causal effect in unfavorable population: {100 * unfavorable_effect:+.0f} percentage points')
    print(f'Causal effect difference with identical observational evidence: {100 * (favorable_effect - unfavorable_effect):.0f} percentage points')


if __name__ == '__main__':
    main()
