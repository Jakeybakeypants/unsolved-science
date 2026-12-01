from fractions import Fraction as F


def aggregate(rows):
    scores = [(nc * dac) * (5 * ep + 5 * ttc + 2 * comfort) / 12
              for nc, dac, ep, ttc, comfort in rows]
    collision_rate = F(sum(nc == 0 for nc, _, _, _, _ in rows), len(rows))
    return sum(scores, F(0)) / len(rows), collision_rate


def safe(progress):
    return (1, 1, progress, 1, 1)


# Synthetic NAVSIM v1 component rows, not simulator outputs.
perfect = safe(F(1))
full_collision_penalty = (0, 1, F(0), 0, 1)
tie_safe = [safe(F(19, 25))] * 100
lower_safe = [safe(F(7, 10))] * 100
risky = [perfect] * 90 + [full_collision_penalty] * 10

results = [aggregate(rows) for rows in (tie_safe, lower_safe, risky)]
for label, (score, collision_rate) in zip(('safe tie', 'safe lower score', 'risky'), results):
    print(f'{label}: exact mean PDMS={score}, full at-fault collision penalty rate={collision_rate}')

assert results == [(F(9, 10), F(0)), (F(7, 8), F(0)), (F(9, 10), F(1, 10))]
assert results[2][0] > results[1][0]
assert results[2][1] == 1 - results[2][0]
print(f'Risky planner leads the lower-scoring safe planner by {results[2][0] - results[1][0]} PDMS despite 10 full at-fault collision penalties per 100 scenarios.')
print('The risky planner attains the maximum full-penalty rate compatible with this mean: each such scenario scores zero and every other scenario scores at most one.')
