from fractions import Fraction as F


def observed_table(risk_without, effect):
    table = {}
    for treatment in (0, 1):
        for pain in (0, 1):
            mass = F(0)
            for base, propensity in zip(risk_without, (F(1, 4), F(3, 4))):
                assignment = propensity if treatment else 1 - propensity
                risk = base + treatment * effect
                assert 0 < risk < 1
                mass += F(1, 2) * assignment * (risk if pain else 1 - risk)
            table[treatment, pain] = mass
    return table


def intervention_risk(risk_without, effect, treatment):
    return sum(base + treatment * effect for base in risk_without) / 2


def brier(table, predictions):
    return sum(mass * (predictions[treatment] - pain) ** 2
               for (treatment, pain), mass in table.items())


def main():
    worlds = {
        'pain benefit': ((F(1, 5), F(4, 5)), -F(1, 10)),
        'pain harm': ((F(3, 10), F(1, 2)), F(1, 10)),
    }
    tables = [observed_table(*world) for world in worlds.values()]
    assert tables[0] == tables[1]
    table = tables[0]
    assert sum(table.values()) == 1
    print('Exact shared observed counts per 200 cases:')
    for treatment in (0, 1):
        print(f'  treatment={treatment}: no pain={200 * table[treatment, 0]}, pain={200 * table[treatment, 1]}')
    predictions = {t: table[t, 1] / (table[t, 0] + table[t, 1]) for t in (0, 1)}
    pooled = sum(table[t, 1] for t in (0, 1))
    baseline = brier(table, {0: pooled, 1: pooled})
    candidate = brier(table, predictions)
    assert (baseline, candidate, baseline - candidate) == (F(99, 400), F(19, 80), F(1, 100))
    print(f'Both worlds: pooled baseline Brier={float(baseline):.4f}, candidate Brier={float(candidate):.4f}, improvement={float(baseline - candidate):.4f}')
    effects = []
    for name, (risks, effect) in worlds.items():
        untreated = intervention_risk(risks, effect, 0)
        treated = intervention_risk(risks, effect, 1)
        effects.append(treated - untreated)
        print(f'{name}: no-treatment risk={float(untreated):.2f}, treatment risk={float(treated):.2f}, causal risk difference={float(treated - untreated):+.2f}')
    assert effects == [-F(1, 10), F(1, 10)]
    print('Baseline improvement is identical despite opposite causal effects; observational resampling cannot distinguish the two worlds.')


if __name__ == '__main__':
    main()
