from fractions import Fraction as F


def observed_table(assignment, response):
    return tuple(
        sum(
            F(1, 2)
            * (assignment[u] if a else 1 - assignment[u])
            * (response[a][u] if y else 1 - response[a][u])
            for u in range(2)
        )
        for a in range(2)
        for y in range(2)
    )


def intervention_risks(response):
    return tuple(sum(row) / 2 for row in response)


models = {
    'Randomized assignment': (
        (F(1, 2), F(1, 2)),
        ((F(13, 50), F(13, 50)), (F(16, 25), F(16, 25))),
    ),
    'Confounded assignment': (
        (F(1, 10), F(9, 10)),
        ((F(1, 5), F(4, 5)), (F(1, 10), F(7, 10))),
    ),
}
tables = []
effects = []
for label, (assignment, response) in models.items():
    assert all(0 < p < 1 for p in assignment)
    table = observed_table(assignment, response)
    tables.append(table)
    r0, r1 = intervention_risks(response)
    effect = r1 - r0
    effects.append(effect)
    print(f'{label}: P(Y=1 | do(A=0))={r0}, P(Y=1 | do(A=1))={r1}, causal risk difference={float(effect):+.2f}')

assert tables[0] == tables[1] == (F(37, 100), F(13, 100), F(18, 100), F(32, 100))
p00, p01, p10, p11 = tables[0]
observed = p11 / (p10 + p11) - p01 / (p00 + p01)
assert observed == effects[0] == F(19, 50)
assert effects[1] == F(-1, 10)
print('Shared exact P(A,Y), ordered 00, 01, 10, 11:', ', '.join(map(str, tables[0])))
print(f'Shared observational risk difference={float(observed):+.2f}; causal sign reverses despite identical observable distributions.')
