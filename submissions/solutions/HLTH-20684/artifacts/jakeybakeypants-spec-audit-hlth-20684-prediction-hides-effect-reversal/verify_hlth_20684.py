from fractions import Fraction as F

# Synthetic endpoint: survival at a specified time.
# A=0 is cetuximab with radiotherapy; A=1 is cisplatin with radiotherapy.
# U is an unrecorded binary prognostic factor with equal population weights.
# Within each U stratum, assignment is independent of potential outcomes.
p_cisplatin = (F(1, 4), F(3, 4))


def observed_table(risks):
    table = {}
    for a in (0, 1):
        for y in (0, 1):
            mass = F(0)
            for u, p in enumerate(p_cisplatin):
                assignment = p if a else 1 - p
                survival = risks[u][a]
                mass += F(1, 2) * assignment * (survival if y else 1 - survival)
            table[a, y] = mass
    return table


def causal_difference(risks):
    return sum((row[1] - row[0] for row in risks), F(0)) / 2


world_a = ((F(2, 5), F(3, 5)), (F(2, 5), F(3, 5)))
world_b = ((F(1, 4), F(3, 20)), (F(17, 20), F(3, 4)))
observed = observed_table(world_a)
assert observed == observed_table(world_b)
assert sum(observed.values()) == 1

scores = {a: observed[a, 1] / (observed[a, 0] + observed[a, 1]) for a in (0, 1)}
pooled = sum(observed[a, 1] for a in (0, 1))
baseline = sum(mass * (pooled - y)**2 for (a, y), mass in observed.items())
arm_model = sum(mass * (scores[a] - y)**2 for (a, y), mass in observed.items())
effect_a = causal_difference(world_a)
effect_b = causal_difference(world_b)
assert baseline == F(1, 4) and arm_model == F(6, 25)
assert scores[1] - scores[0] == effect_a == F(1, 5)
assert effect_b == -F(1, 10)

print('Identical observed joint distribution in both worlds:')
for a, y in sorted(observed):
    print(f'  P(A={a}, Y={y}) = {observed[a, y]}')
print(f'Observed survival difference, cisplatin minus cetuximab: {float(scores[1] - scores[0]):+.1%}')
print(f'Exact Brier loss in either world: pooled baseline {float(baseline):.2f}, arm model {float(arm_model):.2f}')
print(f'Causal survival difference, world A: {float(effect_a):+.1%}')
print(f'Causal survival difference, world B: {float(effect_b):+.1%}')
print('The same predictive improvement is compatible with opposite treatment rankings.')
