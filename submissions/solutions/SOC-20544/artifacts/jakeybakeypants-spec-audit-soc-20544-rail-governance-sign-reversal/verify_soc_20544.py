from fractions import Fraction as F

# A=1: vertical separation. A=0: vertical integration.
# Y=1: a market meets a prespecified unit operating-cost target.
# U: unobserved market type, with equal prevalence in both models.

def joint_table(assignment, success):
    return {
        (a, y): sum(
            F(1, 2)
            * (assignment[u] if a else 1 - assignment[u])
            * (success[u][a] if y else 1 - success[u][a])
            for u in (0, 1)
        )
        for a in (0, 1) for y in (0, 1)
    }


def effect(success):
    return sum(F(1, 2) * (row[1] - row[0]) for row in success)


randomized = (F(1, 2), F(1, 2))
selected = (F(1, 10), F(9, 10))
positive = ((F(7, 20), F(11, 20)),) * 2
negative = ((F(3, 10), F(1, 10)), (F(4, 5), F(3, 5)))
p = joint_table(randomized, positive)
q = joint_table(selected, negative)
assert p == q and sum(p.values()) == 1
assert all(0 < x < 1 for x in randomized + selected)
observed = {a: p[a, 1] / (p[a, 0] + p[a, 1]) for a in (0, 1)}
brier = sum(p[a, y] * (observed[a] - y) ** 2 for a, y in p)
lo = p[1, 1] - p[0, 1] - (p[1, 0] + p[1, 1])
hi = p[1, 1] - p[0, 1] + (p[0, 0] + p[0, 1])
assert observed[1] - observed[0] == effect(positive) == F(1, 5)
assert effect(negative) == -F(1, 5)
assert brier == F(19, 80) and (lo, hi) == (F(-2, 5), F(3, 5))
print('Identical exact joint probabilities in both models:')
for a, y in p:
    print(f'  P(A={a}, Y={y}) = {p[a, y]}')
print(f'Observed separation advantage: {observed[1] - observed[0]:+.1%}')
print(f'Optimal population Brier loss in either model: {float(brier):.4f}')
print(f'Interventional separation effect, model 1: {effect(positive):+.1%}')
print(f'Interventional separation effect, model 2: {effect(negative):+.1%}')
print(f'Effect bounds from the observed table under consistency alone: [{lo}, {hi}]')
