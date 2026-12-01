from fractions import Fraction as F

# A is high versus low allergen-specific IgG. Y is an immediate allergic response.
# Both models describe the same fixed allergen, challenge and measured IgE stratum.

def joint(states, exposure, response):
    table = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for u, weight in states:
        p = exposure(u)
        for a in (0, 1):
            q = response(a, u)
            assert 0 < p < 1 and 0 < q < 1
            for y in (0, 1):
                table[a, y] += weight * (p if a else 1 - p) * (q if y else 1 - q)
    assert sum(table.values()) == 1
    return table


def contrast(states, response):
    return sum(weight * (response(1, u) - response(0, u)) for u, weight in states)


harmful = [(0, F(1))]
protective = [(0, F(1, 2)), (1, F(1, 2))]
risk_harmful = lambda a, u: F(1, 2) + F(a, 10)
risk_protective = lambda a, u: F(2, 5) + F(u, 2) - F(a, 5)
table_h = joint(harmful, lambda u: F(1, 2), risk_harmful)
table_p = joint(protective, lambda u: F(1, 5) + F(3 * u, 5), risk_protective)
assert table_h == table_p
observed = [table_h[a, 1] / (table_h[a, 0] + table_h[a, 1]) for a in (0, 1)]
tv = sum(abs(table_h[k] - table_p[k]) for k in table_h) / 2
effect_h = contrast(harmful, risk_harmful)
effect_p = contrast(protective, risk_protective)
assert observed == [F(1, 2), F(3, 5)] and tv == 0
assert effect_h == F(1, 10) and effect_p == -F(1, 5)
print('Identical joint counts per 100 observations, rows A=0 and A=1, columns Y=0 and Y=1:')
for a in (0, 1):
    print([int(100 * table_h[a, y]) for y in (0, 1)])
print(f'Total variation distance: {float(tv):.2f}')
print(f'Observed high-minus-low risk difference in both models: {float(observed[1] - observed[0]):+.2f}')
print(f'Interventional high-minus-low risk difference: harmful model {float(effect_h):+.2f}, protective model {float(effect_p):+.2f}')
