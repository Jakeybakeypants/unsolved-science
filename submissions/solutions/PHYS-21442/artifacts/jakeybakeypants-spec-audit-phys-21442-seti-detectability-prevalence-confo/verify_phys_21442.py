from fractions import Fraction as F


def count_law(probabilities):
    law = [F(1)]
    for p in probabilities:
        update = [F(0)] * (len(law) + 1)
        for k, mass in enumerate(law):
            update[k] += mass * (1 - p)
            update[k + 1] += mass * p
        law = update
    return law


def main():
    # Independent targets, one visit each, no false positives.
    # f is host prevalence; d is the chance a host transmits during a visit.
    # Each instrumental detection efficiency e is known conditional on transmission.
    f_a, d_a = F(1, 200), F(1, 2)
    f_b, d_b = F(1, 2), F(1, 200)
    efficiency = [F(1 + i % 4, 4) for i in range(64)]
    p_a = [f_a * d_a * e for e in efficiency]
    p_b = [f_b * d_b * e for e in efficiency]
    assert p_a == p_b  # Independence gives the same full labeled detection law.
    a, b = count_law(p_a), count_law(p_b)
    assert sum(a) == sum(b) == 1
    tv = sum(abs(x - y) for x, y in zip(a, b)) / 2
    assert tv == 0 and a[0] / b[0] == 1 and f_b / f_a == 100
    print(f'Host prevalence: {f_a} versus {f_b}; ratio = {f_b / f_a}')
    print(f'Single-visit prevalence times duty cycle: {f_a * d_a}')
    print('Exact equality of all 64 per-target probabilities implies equality for all 2^64 labeled outcomes.')
    print(f'Total variation over all {len(a)} count outcomes: {tv}')
    print(f'Null-result likelihood ratio: {a[0] / b[0]}')

    # One possible repair: persistent hosts and conditionally independent visits.
    # At unit instrumental efficiency, use the same target for both visits.
    double_a, double_b = f_a * d_a**2, f_b * d_b**2
    assert double_a / double_b == 100
    print(f'Two-visit joint detection at unit efficiency: {double_a} versus {double_b}')


if __name__ == '__main__':
    main()
