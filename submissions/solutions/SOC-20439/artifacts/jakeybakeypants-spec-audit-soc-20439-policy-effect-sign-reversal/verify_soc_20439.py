from collections import Counter
from fractions import Fraction


def make_population(missing_y0, missing_y1):
    population = []
    for assigned, successes in ((0, 40), (1, 60)):
        for index in range(100):
            observed = int(index < successes)
            y0 = observed if assigned == 0 else missing_y0
            y1 = observed if assigned == 1 else missing_y1
            population.append((assigned, y0, y1))
    return population


def observed_table(population):
    return Counter((assigned, (y0, y1)[assigned]) for assigned, y0, y1 in population)


def average_effect(population):
    return Fraction(sum(y1 - y0 for _, y0, y1 in population), len(population))


harmful = make_population(missing_y0=1, missing_y1=0)
beneficial = make_population(missing_y0=0, missing_y1=1)
table = observed_table(harmful)
assert table == observed_table(beneficial)
assert table == {(0, 0): 60, (0, 1): 40, (1, 0): 40, (1, 1): 60}
observed_difference = Fraction(table[1, 1], 100) - Fraction(table[0, 1], 100)
lower, upper = map(average_effect, (harmful, beneficial))
assert observed_difference == Fraction(1, 5)
assert (lower, upper) == (Fraction(-2, 5), Fraction(3, 5))
print(f'Identical observed counts (assignment, outcome): {dict(sorted(table.items()))}')
print(f'Observed difference: {float(observed_difference):+.0%} points'.replace('% points', ' percentage points'))
print(f'Sharp causal bounds for these records: [{float(lower):+.2f}, {float(upper):+.2f}]')
print('Each endpoint is attained by assigning all missing binary outcomes to their minimizing or maximizing values.')
print('The benefit and harm populations have identical observed records.')
