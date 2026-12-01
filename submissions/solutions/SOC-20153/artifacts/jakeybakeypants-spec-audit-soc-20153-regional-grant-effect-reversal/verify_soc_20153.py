from fractions import Fraction as F

# Each region lists latent readiness strata as (population share,
# grant probability, adoption without grant, adoption with grant).
positive = {
    'core': [(F(1), F(2, 5), F(2, 5), F(3, 5))],
    'periphery': [(F(1), F(3, 5), F(9, 20), F(13, 20))],
}
negative = {
    'core': [(F(7, 15), F(1, 7), F(1, 5), F(1, 10)),
             (F(8, 15), F(5, 8), F(4, 5), F(7, 10))],
    'periphery': [(F(17, 60), F(3, 17), F(1, 5), F(1, 10)),
                  (F(43, 60), F(33, 43), F(4, 5), F(7, 10))],
}

def observed(strata):
    assert sum(w for w, p, y0, y1 in strata) == 1
    table = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for w, p, y0, y1 in strata:
        assert all(0 < x < 1 for x in (p, y0, y1))
        for a, pa, risk in ((0, 1 - p, y0), (1, p, y1)):
            table[a, 0] += w * pa * (1 - risk)
            table[a, 1] += w * pa * risk
    return table

def causal_effect(strata):
    return sum(w * (y1 - y0) for w, p, y0, y1 in strata)

def adoption_rate(table, a):
    return table[a, 1] / (table[a, 0] + table[a, 1])

for region in positive:
    first = observed(positive[region])
    second = observed(negative[region])
    tv = sum(abs(first[k] - second[k]) for k in first) / 2
    gap = adoption_rate(first, 1) - adoption_rate(first, 0)
    effect_first = causal_effect(positive[region])
    effect_second = causal_effect(negative[region])
    assert tv == 0 and gap == effect_first == F(1, 5)
    assert effect_second == -F(1, 10)
    print(f'{region}: joint table (no grant/no adoption, no grant/adoption, grant/no adoption, grant/adoption) =', [str(first[k]) for k in sorted(first)])
    print(f'  Observational total variation: {float(tv):.3f}')
    print(f'  Observational adoption gap in both models: {float(gap):+.1%}')
    print(f'  Causal adoption effects: {float(effect_first):+.1%} versus {float(effect_second):+.1%} (percentage-point changes)')
print('With the same region mix, every observational sample has the same law under both models. More data from that law cannot determine the sign of the grant effect.')
