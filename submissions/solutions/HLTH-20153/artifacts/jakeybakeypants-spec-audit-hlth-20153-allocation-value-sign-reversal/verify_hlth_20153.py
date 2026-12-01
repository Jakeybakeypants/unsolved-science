from fractions import Fraction as F

# A is portfolio 1 and B is portfolio 0. Both cost the same.
# Each row specifies historical portfolio, observed outcome, and mass.
observed = ((1, 1, F(3, 8)), (1, 0, F(1, 8)),
            (0, 1, F(1, 8)), (0, 0, F(3, 8)))


def complete(missing_a, missing_b):
    rows = []
    for arm, outcome, mass in observed:
        p = missing_b if arm else missing_a
        for other in (0, 1):
            y0, y1 = (other, outcome) if arm else (outcome, other)
            rows.append((arm, y0, y1, mass * (p if other else 1 - p)))
    return rows


def observable_law(rows):
    law = {}
    for arm, y0, y1, mass in rows:
        key = (arm, y1 if arm else y0)
        law[key] = law.get(key, F(0)) + mass
    return law


def policy_values(rows):
    return tuple(sum(row[index] * row[3] for row in rows) for index in (2, 1))


world_1 = complete(F(7, 8), F(1, 8))
world_2 = complete(F(1, 8), F(7, 8))
law = observable_law(world_1)
assert law == observable_law(world_2)
assert sum(law.values()) == 1

# Illustrative reproducible simulator: treat historical arm means as policy values.
sim_a, sim_b = (
    law[(arm, 1)] / (law[(arm, 0)] + law[(arm, 1)]) for arm in (1, 0)
)
sim_base = (sim_a + sim_b) / 2
sim_gain = sim_a - sim_base
assert sim_gain == F(1, 4)
print('Identical historical joint probabilities:', sorted(law.items()))
print(f'Simulated outcome: all-A={sim_a}, randomized 50:50 baseline={sim_base}, gain={sim_gain}')

gains = []
for label, world in enumerate((world_1, world_2), start=1):
    value_a, value_b = policy_values(world)
    base = (value_a + value_b) / 2
    gain = value_a - base
    gains.append(gain)
    print(f'World {label}: true all-A={value_a}, all-B={value_b}, baseline={base}, gain={gain}')
assert gains == [F(5, 16), F(-1, 16)]
print('PROOF: the same 25 percentage point benchmark gain is compatible with a true gain of 31.25 points or a true loss of 6.25 points.')
