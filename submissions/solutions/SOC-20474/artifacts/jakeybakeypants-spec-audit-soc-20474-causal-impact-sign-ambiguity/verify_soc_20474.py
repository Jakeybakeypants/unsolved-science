from fractions import Fraction as F


def observed_table(strata):
    table = {}
    for a in (0, 1):
        for y in (0, 1):
            table[a, y] = sum(
                w * (e if a else 1 - e) * (p[a] if y else 1 - p[a])
                for w, e, p in strata
            )
    return table


def causal_effect(strata):
    return sum(w * (p[1] - p[0]) for w, e, p in strata)


def brier(table):
    rates = {a: table[a, 1] / (table[a, 0] + table[a, 1]) for a in (0, 1)}
    return sum(mass * (y - rates[a]) ** 2 for (a, y), mass in table.items())


# Rows are population share, aid receipt probability, and recovery risks
# under no aid and aid. Receipt is independent of potential outcomes
# conditional on the row. The row is not observed by the evaluator.
benefit = [(F(1), F(1, 2), (F(3, 10), F(7, 10)))]
harm = [
    (F(1, 2), F(9, 10), (F(39, 40), F(31, 40))),
    (F(1, 2), F(1, 10), (F(9, 40), F(1, 40))),
]
p, q = observed_table(benefit), observed_table(harm)
assert p == q == {(0, 0): F(35, 100), (0, 1): F(15, 100), (1, 0): F(15, 100), (1, 1): F(35, 100)}
assert brier(p) == brier(q) == F(21, 100)
assert causal_effect(benefit) == F(2, 5)
assert causal_effect(harm) == -F(1, 5)
print('Observable joint probabilities P(aid, recovery), identical in both worlds:', {k: str(v) for k, v in p.items()})
print('Observable total variation:', sum(abs(p[k] - q[k]) for k in p) / 2)
print('Recovery with aid: 70%; recovery without aid: 30%; observed gap: +40 percentage points')
print(f'Population Brier score for the optimal observational predictor: {float(brier(p)):.2f} in both worlds')
for name, model in [('Randomized benefit', benefit), ('Confounded harm', harm)]:
    print(f'{name}: causal recovery effect {float(100 * causal_effect(model)):+.0f} percentage points')
print('An independent observational cohort drawn the same way cannot distinguish these worlds.')