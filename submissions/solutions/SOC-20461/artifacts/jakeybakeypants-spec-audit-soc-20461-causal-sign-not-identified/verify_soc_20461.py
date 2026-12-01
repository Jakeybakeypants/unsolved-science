from fractions import Fraction as F


def joint_table(strata):
    # Each stratum gives its weight, probability of internalization,
    # and success probabilities under external and internal governance.
    table = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for weight, propensity, q0, q1 in strata:
        for a, p_a, q in ((0, 1 - propensity, q0), (1, propensity, q1)):
            table[a, 0] += weight * p_a * (1 - q)
            table[a, 1] += weight * p_a * q
    return table


def risk(table, a):
    return table[a, 1] / (table[a, 0] + table[a, 1])


def intervention_risks(strata):
    return tuple(sum(s[0] * s[2 + a] for s in strata) for a in (0, 1))


def main():
    beneficial = [(F(1), F(1, 2), F(32, 100), F(72, 100))]
    harmful = [
        (F(1, 2), F(1, 10), F(25, 100), F(9, 100)),
        (F(1, 2), F(9, 10), F(95, 100), F(79, 100)),
    ]
    left = joint_table(beneficial)
    right = joint_table(harmful)
    total_variation = sum(abs(left[k] - right[k]) for k in left) / 2
    gap = risk(left, 1) - risk(left, 0)
    b0, b1 = intervention_risks(beneficial)
    h0, h1 = intervention_risks(harmful)
    assert total_variation == 0
    assert all(p > 0 for p in left.values())
    assert gap == b1 - b0 == F(2, 5)
    assert h1 - h0 == -F(4, 25)
    print('Observable P(governance, success):', {k: str(v) for k, v in left.items()})
    print(f'Total variation between observable laws: {total_variation} (exact)')
    print(f'Observed success difference in both models: {100 * float(gap):+.0f} percentage points')
    print(f'Intervention effect, beneficial model: {100 * float(b1 - b0):+.0f} percentage points')
    print(f'Intervention effect, harmful model: {100 * float(h1 - h0):+.0f} percentage points')
    print('The same observational evidence supports opposite intervention signs unless the protocol requires identification.')


if __name__ == '__main__':
    main()
