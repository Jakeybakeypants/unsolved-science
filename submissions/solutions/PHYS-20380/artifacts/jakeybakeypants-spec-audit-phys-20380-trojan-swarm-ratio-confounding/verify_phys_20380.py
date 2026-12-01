from fractions import Fraction as F
from math import comb


def detected_rates(population, completeness):
    assert all(0 < p < 1 for p in completeness)
    return tuple(n * p for n, p in zip(population, completeness))


def conditional_count_law(total, rates):
    p = rates[0] / sum(rates)
    return tuple(comb(total, k) * p**k * (1 - p)**(total - k)
                 for k in range(total + 1))


def main():
    pop_a, eff_a = (400, 200), (F(1, 2), F(1, 2))
    pop_b, eff_b = (250, 500), (F(4, 5), F(1, 5))
    rates_a = detected_rates(pop_a, eff_a)
    rates_b = detected_rates(pop_b, eff_b)
    ratio_a, ratio_b = F(*pop_a), F(*pop_b)
    assert ratio_a > 1 > ratio_b
    assert rates_a == rates_b == (200, 100)

    # Independent Poisson populations with independent detection thin to
    # independent Poisson counts. Equal rate pairs fix the whole joint law.
    total = 300
    law_a = conditional_count_law(total, rates_a)
    law_b = conditional_count_law(total, rates_b)
    assert sum(law_a) == sum(law_b) == 1
    tv = sum(abs(a - b) for a, b in zip(law_a, law_b)) / 2
    assert tv == 0
    assert law_a[200] / law_b[200] == 1
    print('Intrinsic L4/L5 ratios:', ratio_a, 'versus', ratio_b)
    print('Exact detected Poisson rates in both worlds:', *rates_a)
    print('Conditional total variation over', len(law_a), 'count splits:', tv)
    print('Exact likelihood ratio at detected counts (200, 100):', law_a[200] / law_b[200])
    print('The unconditional count laws also coincide: their two Poisson rates are identical.')


if __name__ == '__main__':
    main()
