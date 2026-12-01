from fractions import Fraction as F
from itertools import product


def observational_table(low, high):
    assignment = (F(1, 10), F(9, 10))
    risks = (low, high)
    table = {}
    for a, y in product((0, 1), repeat=2):
        table[a, y] = sum(
            F(1, 2)
            * (assignment[u] if a else 1 - assignment[u])
            * (risks[u][a] if y else 1 - risks[u][a])
            for u in (0, 1)
        )
    return table


def causal_effect(low, high):
    return ((low[1] - low[0]) + (high[1] - high[0])) / 2


def main():
    beneficial = ((F(1, 5), F(4, 5)),) * 2
    harmful = ((F(1, 9), F(0)), (F(1), F(8, 9)))
    good_table = observational_table(*beneficial)
    bad_table = observational_table(*harmful)
    assert good_table == bad_table
    association = good_table[1, 1] / F(1, 2) - good_table[0, 1] / F(1, 2)
    good_effect = causal_effect(*beneficial)
    bad_effect = causal_effect(*harmful)
    assert (association, good_effect, bad_effect) == (F(3, 5), F(3, 5), -F(1, 9))
    print('Synthetic projects: A = open innovation, Y = reaches a fixed bottle qualification endpoint')
    print('Identical joint probabilities in both models:')
    for (a, y), probability in good_table.items():
        print(f'  P(A={a}, Y={y}) = {probability}')
    print(f'Observed qualification-rate difference: {100 * float(association):+.2f} percentage points')
    print(f'Causal effect in beneficial model: {100 * float(good_effect):+.2f} percentage points')
    print(f'Causal effect in harmful model: {100 * float(bad_effect):+.2f} percentage points')
    print('Every observational sample of A and Y has the same likelihood under both models.')
    print('Repeating the bottle qualification test can confirm Y without identifying the effect of A.')


if __name__ == '__main__':
    main()
