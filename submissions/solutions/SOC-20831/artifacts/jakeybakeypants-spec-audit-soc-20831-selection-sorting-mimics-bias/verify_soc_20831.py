from collections import Counter
from fractions import Fraction
from itertools import product


def observe(world, latent, gate, u, v, assigned=None):
    if world == 'sorting':
        natural_group = latent if gate < 3 else 1 - latent
        group = natural_group if assigned is None else assigned
        flag = latent
    elif world == 'response':
        group = latent if assigned is None else assigned
        flag = int(gate < 1 + 2 * group)
    else:
        raise ValueError(world)
    return group, 30 + u + 4 * flag, 10 + u + v + 2 * flag


def contrast(table, index):
    means = []
    for group in (0, 1):
        rows = [(row[index], count) for row, count in table.items() if row[0] == group]
        means.append(Fraction(sum(value * count for value, count in rows), sum(count for value, count in rows)))
    return means[1] - means[0]


def main():
    states = list(product(range(2), range(4), range(-3, 4), range(-2, 3)))
    sorting = Counter(observe('sorting', *state) for state in states)
    response = Counter(observe('response', *state) for state in states)
    tv = Fraction(sum(abs(sorting[key] - response[key]) for key in sorting.keys() | response.keys()), 2 * len(states))
    assert sorting == response and tv == 0
    print(f'Exact observational total variation: {tv}')
    print(f'Shared observational score contrast: {contrast(sorting, 1)} points')
    print(f'Shared observational desirability proxy contrast: {contrast(sorting, 2)} points')
    assert contrast(sorting, 1) == 2 and contrast(sorting, 2) == 1
    for world, expected in [('sorting', (0, 0)), ('response', (2, 1))]:
        paired = [(observe(world, *state, assigned=0), observe(world, *state, assigned=1)) for state in states]
        effects = tuple(Fraction(sum(high[index] - low[index] for low, high in paired), len(states)) for index in (1, 2))
        assert effects == expected
        print(f'{world}: causal score shift = {effects[0]} points; causal proxy shift = {effects[1]} points')
    print('Same full observational distribution, different causal effects.')


if __name__ == '__main__':
    main()
