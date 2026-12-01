from fractions import Fraction as F


def observed_joint(retraction, reward):
    joint = {}
    for a in (0, 1):
        for y in (0, 1):
            joint[a, y] = sum(
                F(1, 2)
                * (retraction[u] if a else 1 - retraction[u])
                * (reward[u][a] if y else 1 - reward[u][a])
                for u in (0, 1)
            )
    return joint


def causal_risk_difference(reward):
    return sum(F(1, 2) * (row[1] - row[0]) for row in reward)


# U is unobserved prior prestige; columns of reward are indexed by retraction status.
retraction = (F(1, 5), F(4, 5))
positive = ((F(2, 5), F(3, 5)), (F(2, 5), F(3, 5)))
negative = ((F(3, 10), F(1, 5)), (F(4, 5), F(7, 10)))
first = observed_joint(retraction, positive)
second = observed_joint(retraction, negative)
assert first == second
assert first == {(0, 0): F(3, 10), (0, 1): F(1, 5), (1, 0): F(1, 5), (1, 1): F(3, 10)}
risks = [first[a, 1] / (first[a, 0] + first[a, 1]) for a in (0, 1)]
brier = sum(p * (risks[a] - y) ** 2 for (a, y), p in first.items())
effects = [causal_risk_difference(model) for model in (positive, negative)]
assert risks[1] - risks[0] == F(1, 5)
assert brier == F(6, 25)
assert effects == [F(1, 5), -F(1, 10)]
print('Both worlds: joint probabilities for (A,Y) = (0,0), (0,1), (1,0), (1,1):', ', '.join(str(p) for p in first.values()))
print(f'Both worlds: observed reward gap = {float(risks[1] - risks[0]):+.0%}; calibrated population Brier score = {float(brier):.2f}')
print('True causal reward risk differences: positive world +20 percentage points; negative world -10 percentage points.')
