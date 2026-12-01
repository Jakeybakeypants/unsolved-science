from fractions import Fraction as F


def observed_table(strata):
    return tuple(
        sum(
            weight * (p_funded if funded else 1 - p_funded)
            * (rates[funded] if success else 1 - rates[funded])
            for weight, p_funded, rates in strata
        )
        for funded in (0, 1)
        for success in (0, 1)
    )


def average_treatment_effect(strata):
    return sum(weight * (rates[1] - rates[0]) for weight, _, rates in strata)


def main():
    randomized = [(F(1), F(1, 2), (F(8, 25), F(13, 25)))]
    confounded = [
        (F(1, 2), F(1, 5), (F(5, 25), F(1, 25))),
        (F(1, 2), F(4, 5), (F(20, 25), F(16, 25))),
    ]
    table = observed_table(randomized)
    assert table == observed_table(confounded) == (F(17, 50), F(8, 50), F(12, 50), F(13, 50))
    observed_gap = table[3] / sum(table[2:]) - table[1] / sum(table[:2])
    randomized_effect = average_treatment_effect(randomized)
    confounded_effect = average_treatment_effect(confounded)
    assert observed_gap == randomized_effect == F(1, 5)
    assert confounded_effect == -F(4, 25)
    print('Shared exact probabilities for (unfunded failure, unfunded success, funded failure, funded success):', ', '.join(map(str, table)))
    print(f'Success-rate gap in both observed populations: {float(observed_gap):+.1%}')
    print(f'Causal effect with randomized funding: {float(randomized_effect):+.1%}')
    print(f'Causal effect with funding selected on hidden baseline readiness: {float(confounded_effect):+.1%}')
    print(f'Causal discrepancy with identical observed data: {100 * float(randomized_effect - confounded_effect):.1f} percentage points')


if __name__ == '__main__':
    main()
