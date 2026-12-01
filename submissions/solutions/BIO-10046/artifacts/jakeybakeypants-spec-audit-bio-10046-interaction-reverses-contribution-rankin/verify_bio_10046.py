from fractions import Fraction
from itertools import product


def mean(values):
    values = list(values)
    return sum(values, Fraction(0)) / len(values)


rows = [(g, e, g + e + 2 * g * e) for g, e in product((-1, 1), repeat=2)]
center = mean(y for _, _, y in rows)
total = mean((y - center) ** 2 for _, _, y in rows)


def marginal_variance(axis):
    conditional = {level: mean(row[2] for row in rows if row[axis] == level)
                   for level in (-1, 1)}
    return mean((conditional[row[axis]] - center) ** 2 for row in rows)


g_main = marginal_variance(0)
e_main = marginal_variance(1)
interaction = total - g_main - e_main
g_first = (g_main / total, (total - g_main) / total)
e_first = ((total - e_main) / total, e_main / total)
assert (total, g_main, e_main, interaction) == (6, 1, 1, 4)
assert sum(g_first) == sum(e_first) == 1
assert g_first[0] < g_first[1] and e_first[0] > e_first[1]

print('Exact outcome table (G, E, Y):', rows)
print(f'Total variance: {total}; G main: {g_main}; E main: {e_main}; G x E: {interaction}')
print(f'Add G first: G={g_first[0]}, E={g_first[1]} (environment ranks higher)')
print(f'Add E first: G={e_first[0]}, E={e_first[1]} (genetics ranks higher)')
print('The outcome table and total explained variance are identical. Only attribution order changes.')
