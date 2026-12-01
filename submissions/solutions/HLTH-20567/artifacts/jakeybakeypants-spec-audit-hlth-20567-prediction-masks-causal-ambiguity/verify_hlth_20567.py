from fractions import Fraction as F
from itertools import product


def observed_law(exposure, risk):
    return {
        (x, y): sum(
            F(1, 2)
            * (exposure[u] if x else 1 - exposure[u])
            * (risk[u][x] if y else 1 - risk[u][x])
            for u in range(2)
        )
        for x, y in product(range(2), repeat=2)
    }


def intervention_risks(risk):
    return tuple(sum(F(1, 2) * risk[u][x] for u in range(2)) for x in range(2))


def brier(law, prediction):
    return sum(p * (y - prediction[x]) ** 2 for (x, y), p in law.items())


# Synthetic clinical example: X = infection during a specified window;
# Y = pregnancy loss by a specified horizon; U = unobserved risk stratum.
causal_risk = ((F(1, 10), F(1, 5)),) * 2
confounded_risk = ((F(1, 20),) * 2, (F(1, 4),) * 2)
a = observed_law((F(1, 2), F(1, 2)), causal_risk)
b = observed_law((F(1, 4), F(3, 4)), confounded_risk)
tv = sum(abs(a[k] - b[k]) for k in a) / 2
assert tv == 0
prediction = tuple(a[x, 1] / (a[x, 0] + a[x, 1]) for x in range(2))
prevalence = sum(a[x, 1] for x in range(2))
baseline = (prevalence,) * 2
scores = [(brier(law, baseline), brier(law, prediction)) for law in (a, b)]
assert scores == [(F(51, 400), F(1, 8))] * 2
print(f'Observed joint-law total variation: {tv}')
print(f'Observed risks by exposure: {tuple(map(str, prediction))}')
for name, risk, (base, score) in zip(('causal', 'confounded'), (causal_risk, confounded_risk), scores):
    r0, r1 = intervention_risks(risk)
    print(f'{name}: Brier baseline={float(base):.4f}, predictor={float(score):.4f}, gain={float(base-score):.4f}')
    print(f'{name}: intervention risks={float(r0):.3f}, {float(r1):.3f}; causal risk difference={float(r1-r0):+.3f}')
assert intervention_risks(causal_risk) == (F(1, 10), F(1, 5))
assert intervention_risks(confounded_risk) == (F(3, 20), F(3, 20))
