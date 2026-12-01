from fractions import Fraction as F


def observed_table(risk):
    table = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for u, p_early in enumerate((F(1, 5), F(4, 5))):
        for a, p_action in enumerate((1 - p_early, p_early)):
            p_event = risk[u][a]
            table[a, 0] += p_action * (1 - p_event) / 2
            table[a, 1] += p_action * p_event / 2
    return table


def intervention_risks(risk):
    return tuple((risk[0][a] + risk[1][a]) / 2 for a in (0, 1))


def main():
    # Synthetic fixed-landmark comparison: 0 is protocolized deferral, 1 is removal now.
    # Rows are equally prevalent latent risk strata; columns are action-specific risks.
    protective = ((F(1, 10), F(1, 20)), (F(3, 5), F(29, 80)))
    harmful = ((F(9, 50), F(11, 50)), (F(7, 25), F(8, 25)))
    table = observed_table(protective)
    assert table == observed_table(harmful)
    assert tuple(table.values()) == (F(2, 5), F(1, 10), F(7, 20), F(3, 20))
    print('Exact shared observational table P(action, event):')
    for (a, y), mass in table.items():
        print(f'  action={a}, event={y}: {mass}')

    # Illustrative simulator: treat observed rates as intervention risks.
    simulated = tuple(table[a, 1] / (table[a, 0] + table[a, 1]) for a in (0, 1))
    baseline = 1
    candidate = min(range(2), key=simulated.__getitem__)
    apparent_gain = simulated[baseline] - simulated[candidate]
    assert candidate == 0 and apparent_gain == F(1, 10)
    print(f'Observationally calibrated simulator: candidate beats illustrative baseline by {100 * float(apparent_gain):.3f} percentage points.')

    gains = []
    for label, world in (('removal protective', protective), ('removal harmful', harmful)):
        actual = intervention_risks(world)
        gain = actual[baseline] - actual[candidate]
        gains.append(gain)
        best = min(range(2), key=actual.__getitem__)
        print(f'{label}: deferral risk={float(actual[0]):.5f}, removal risk={float(actual[1]):.5f}, best action={best}, candidate gain vs baseline={100 * float(gain):+.3f} percentage points.')
    assert gains == [F(-23, 160), F(1, 25)]
    print('PROOF: identical observable distributions admit opposite policy rankings; the simulated winner can increase event risk.')


if __name__ == '__main__':
    main()
