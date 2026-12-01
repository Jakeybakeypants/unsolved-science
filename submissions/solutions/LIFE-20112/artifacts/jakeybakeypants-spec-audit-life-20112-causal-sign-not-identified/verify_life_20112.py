from fractions import Fraction as F


def observational_table(carrier_probs, disease_risks):
    return tuple(
        sum(
            F(1, 2)
            * (carrier_probs[u] if g else 1 - carrier_probs[u])
            * (disease_risks[u][g] if y else 1 - disease_risks[u][g])
            for u in (0, 1)
        )
        for g in (0, 1) for y in (0, 1)
    )


def intervention_risks(disease_risks):
    return tuple(sum(F(1, 2) * row[g] for row in disease_risks) for g in (0, 1))


def main():
    # U is an unobserved background stratum with equal population weights.
    risk_increasing = ((F(5, 100), F(7, 100)),) * 2
    protective = ((F(3, 100), F(1, 100)), (F(11, 100), F(9, 100)))
    table_a = observational_table((F(1, 2), F(1, 2)), risk_increasing)
    table_b = observational_table((F(1, 4), F(3, 4)), protective)
    assert table_a == table_b == (F(19, 40), F(1, 40), F(93, 200), F(7, 200))
    p00, p01, p10, p11 = table_a
    counts = tuple(2000 * p for p in table_a)
    assert all(c.denominator == 1 for c in counts)
    odds_ratio = p00 * p11 / (p01 * p10)
    obs_risks = (p01 / (p00 + p01), p11 / (p10 + p11))
    risks_a = intervention_risks(risk_increasing)
    risks_b = intervention_risks(protective)
    rd_a, rd_b = (r[1] - r[0] for r in (risks_a, risks_b))
    assert odds_ratio == F(133, 93)
    assert rd_a == F(1, 50) and rd_b == -F(1, 50)
    tv = sum(abs(a - b) for a, b in zip(table_a, table_b)) / 2
    assert tv == 0
    print('Shared expected cohort counts (noncarrier controls, noncarrier cases, carrier controls, carrier cases):', tuple(int(c) for c in counts))
    print(f'Shared observed disease risks: {float(obs_risks[0]):.1%} vs {float(obs_risks[1]):.1%}; odds ratio = {float(odds_ratio):.6f}')
    print(f'World A causal risk difference: {100 * float(rd_a):+.1f} percentage points')
    print(f'World B causal risk difference: {100 * float(rd_b):+.1f} percentage points')
    print('Observational total variation = 0 exactly; any number of independent genotype-outcome replications preserves equality of the data laws.')
    print('With equal prior weights, a forced causal-sign decision based only on those data has 50% error.')


if __name__ == '__main__':
    main()
