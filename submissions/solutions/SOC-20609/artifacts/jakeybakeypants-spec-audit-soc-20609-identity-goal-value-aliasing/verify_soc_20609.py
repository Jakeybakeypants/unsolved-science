from math import exp, isclose, log, log1p

# Rows contain identity relevance, goal alignment, choices, and trials.
# Both stages can use independent cohorts while repeating this design.
screen = [(-1, -1, 20, 100), (1, 1, 80, 100)]
confirmation = [(-1, -1, 60, 300), (1, 1, 240, 300)]
w = log(4)
identity_only = (w, 0.0)
goal_only = (0.0, w)


def probability(weights, identity, goal):
    z = weights[0] * identity + weights[1] * goal
    return 1 / (1 + exp(-z))


def nll(weights, rows):
    total = 0.0
    for identity, goal, choices, trials in rows:
        p = probability(weights, identity, goal)
        total -= choices * log(p) + (trials - choices) * log1p(-p)
    return total


for name, rows in [('screen', screen), ('confirmation', confirmation)]:
    aa = sum(n * i * i for i, g, y, n in rows)
    ab = sum(n * i * g for i, g, y, n in rows)
    bb = sum(n * g * g for i, g, y, n in rows)
    determinant = aa * bb - ab * ab
    assert determinant == 0 and aa > 0
    first = nll(identity_only, rows)
    second = nll(goal_only, rows)
    saturated = -sum(y * log(y / n) + (n - y) * log1p(-y / n) for i, g, y, n in rows)
    assert isclose(first, second, abs_tol=1e-12)
    assert isclose(first, saturated, abs_tol=1e-12)
    assert all(isclose(probability(identity_only, i, g), y / n, abs_tol=1e-12) for i, g, y, n in rows)
    print(f'{name}: weighted design determinant={determinant}; identity-only NLL={first:.6f}; goal-only NLL={second:.6f}; saturated NLL={saturated:.6f}')

p_identity = probability(identity_only, 1, -1)
p_goal = probability(goal_only, 1, -1)
assert isclose(p_identity - p_goal, 0.6, abs_tol=1e-12)
print(f'Unmeasured discordant condition (identity=+1, goal=-1): identity-only={p_identity:.2%}; goal-only={p_goal:.2%}; gap={100 * (p_identity - p_goal):.0f} percentage points')
print(f'At fixed goal alignment, changing identity from -1 to +1 implies odds ratios of {exp(2 * w):.0f} versus 1.')
