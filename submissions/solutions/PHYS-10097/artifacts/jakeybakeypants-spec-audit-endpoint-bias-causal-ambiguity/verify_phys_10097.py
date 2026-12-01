from fractions import Fraction as F
from math import comb


def endpoint(p_l, l_to_d, d_to_l):
    return p_l * (1 - l_to_d) + (1 - p_l) * d_to_l


def count_distribution(n, p_l):
    return tuple(comb(n, k) * p_l**k * (1 - p_l)**(n - k)
                 for k in range(n + 1))


def main():
    inherited = (F(7, 8), F(1, 6), F(1, 6))
    generated = (F(1, 2), F(1, 8), F(5, 8))
    p_inherited = endpoint(*inherited)
    p_generated = endpoint(*generated)
    assert p_inherited == p_generated == F(3, 4)
    n = 20
    dist_a = count_distribution(n, p_inherited)
    dist_b = count_distribution(n, p_generated)
    assert sum(dist_a) == sum(dist_b) == 1
    tv = sum(abs(a - b) for a, b in zip(dist_a, dist_b)) / 2
    assert tv == 0
    racemic_a = endpoint(F(1, 2), *inherited[1:])
    racemic_b = endpoint(F(1, 2), *generated[1:])
    assert (racemic_a, racemic_b) == (F(1, 2), F(3, 4))
    print(f'Endpoint L fraction: inherited={p_inherited}, generated={p_generated}')
    print(f'Endpoint enantiomeric excess: {2 * p_inherited - 1}')
    print(f'Total variation over all {n + 1} endpoint count outcomes: {tv}')
    print(f'From a racemic start with unchanged dynamics: inherited={racemic_a}, generated={racemic_b}')
    print(f'Interventional difference in L fraction: {racemic_b - racemic_a}')


if __name__ == '__main__':
    main()
