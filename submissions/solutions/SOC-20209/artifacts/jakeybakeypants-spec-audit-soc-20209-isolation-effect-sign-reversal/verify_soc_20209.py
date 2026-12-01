from fractions import Fraction as F


def observed_table(strata):
    # Each row gives population share, enrollment probability, and
    # probabilities of being non-isolated under control and treatment.
    table = {}
    for a in (0, 1):
        for y in (0, 1):
            table[a, y] = sum(
                share * (p if a else 1 - p)
                * (risks[a] if y else 1 - risks[a])
                for share, p, *risks in strata
            )
    return table


def causal_effect(strata):
    return sum(share * (y1 - y0) for share, p, y0, y1 in strata)


randomized = [(F(1), F(1, 2), F(1, 4), F(3, 4))]
confounded = [
    (F(1, 2), F(9, 10), F(37, 40), F(33, 40)),
    (F(1, 2), F(1, 10), F(7, 40), F(3, 40)),
]
assert all(0 < p < 1 for _, p, _, _ in randomized + confounded)
table = observed_table(randomized)
assert table == observed_table(confounded)
assert sum(table.values()) == 1
rates = {a: table[a, 1] / (table[a, 0] + table[a, 1]) for a in (0, 1)}
gap = rates[1] - rates[0]
brier = sum(prob * (rates[a] - y)**2 for (a, y), prob in table.items())
benefit = causal_effect(randomized)
harm = causal_effect(confounded)
assert gap == benefit == F(1, 2)
assert harm == F(-1, 10)
assert all(y1 < y0 for _, _, y0, y1 in confounded)
assert brier == F(3, 16)
print('Identical observed joint probabilities (enrollment, non-isolation):',
      {key: str(value) for key, value in table.items()})
print('Non-isolation rates for enrolled and unenrolled:', rates[1], rates[0])
print('Observed difference in both worlds: +50 percentage points')
print('Population Brier loss of the same calibrated predictor in both worlds:', brier)
print('True enrollment effect in randomized world: +50 percentage points')
print('True enrollment effect in confounded world: -10 percentage points')
print('Exact result: the full observed distribution does not identify even the sign.')
