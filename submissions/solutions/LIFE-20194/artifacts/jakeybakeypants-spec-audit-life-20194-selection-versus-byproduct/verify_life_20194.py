from fractions import Fraction as F


def bernoulli(bit, p):
    return p if bit else 1 - p


def byproduct_table(p_hidden):
    return {
        (c, w): sum(
            bernoulli(h, p_hidden)
            * bernoulli(c, F(1 + 2 * h, 4))
            * bernoulli(w, F(1 + 3 * h, 5))
            for h in (0, 1)
        )
        for c in (0, 1) for w in (0, 1)
    }


def direct_parameters(table):
    prevalence = sum(table[1, w] for w in (0, 1))
    fitness = {
        c: table[c, 1] / sum(table[c, w] for w in (0, 1))
        for c in (0, 1)
    }
    return prevalence, fitness


for z, p_hidden in enumerate((F(1, 4), F(1, 2))):
    byproduct = byproduct_table(p_hidden)
    prevalence, fitness = direct_parameters(byproduct)
    direct = {
        (c, w): bernoulli(c, prevalence) * bernoulli(w, fitness[c])
        for c in (0, 1) for w in (0, 1)
    }
    tv = sum(abs(direct[k] - byproduct[k]) for k in direct) / 2
    direct_effect = fitness[1] - fitness[0]
    byproduct_do_fitness = {
        c: sum(bernoulli(h, p_hidden) * F(1 + 3 * h, 5) for h in (0, 1))
        for c in (0, 1)
    }
    byproduct_effect = byproduct_do_fitness[1] - byproduct_do_fitness[0]
    assert sum(byproduct.values()) == sum(direct.values()) == 1
    assert min(byproduct.values()) > 0
    assert tv == 0
    assert direct_effect == (F(6, 25), F(3, 10))[z]
    assert byproduct_effect == 0
    print(f'Randomized environment Z={z}: joint cells (00, 01, 10, 11) = {list(byproduct.values())}')
    print(f'  Joint total variation = {tv}; observed fitness gap = {fitness[1] - fitness[0]}')
    print(f'  Fitness effect of setting C from 0 to 1: direct = {direct_effect}; byproduct = {byproduct_effect}')

print('Exact equality holds within each randomized environment, not just after pooling.')
print('The measured outcomes cannot distinguish the causal claims, even with unlimited data.')
