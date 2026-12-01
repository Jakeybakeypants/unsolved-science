from fractions import Fraction as F


def observed(p_income, risk):
    return {(a, y): sum(F(1, 2) * (p_income[u] if a else 1 - p_income[u])
                       * (risk[u][a] if y else 1 - risk[u][a])
                       for u in (0, 1))
            for a in (0, 1) for y in (0, 1)}


def intervention_effect(risk):
    return sum(F(1, 2) * (row[1] - row[0]) for row in risk)


positive = [(F(42, 100), F(58, 100))] * 2
negative = [(F(3, 10), F(1, 10)), (F(9, 10), F(7, 10))]
p = observed([F(1, 2)] * 2, positive)
q = observed([F(1, 5), F(4, 5)], negative)
tv = sum(abs(p[k] - q[k]) for k in p) / 2
rates = {a: p[a, 1] / (p[a, 0] + p[a, 1]) for a in (0, 1)}
brier = sum(p[a, y] * (rates[a] - y) ** 2 for a, y in p)
effects = [intervention_effect(r) for r in (positive, negative)]
assert p == q and all(v > 0 for v in p.values())
assert effects == [F(4, 25), -F(1, 5)]
print('Shared joint probabilities P(A,Y):', {k: float(v) for k, v in p.items()})
print('Exact observational total variation:', tv)
print('Shared observed risk difference:', float(rates[1] - rates[0]))
print('Shared population Brier loss:', float(brier))
print('Interventional risk differences:', [float(x) for x in effects])
print('Causal-effect gap in percentage points:', float(100 * abs(effects[0] - effects[1])))