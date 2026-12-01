def observed(arms):
    return tuple((yes, no, hidden_yes + hidden_no)
                 for yes, no, hidden_yes, hidden_no in arms)


def effect(arms):
    rates = [100 * (yes + hidden_yes) / sum(arm)
             for arm in arms
             for yes, no, hidden_yes, hidden_no in [arm]]
    return rates[1] - rates[0]


# Each arm is a conditional population distribution in units of 1 percent.
# Columns: reported success, reported failure, hidden success, hidden failure.
# Arms: randomized control and intervention, with equal assignment probability.
world_a = ((8, 12, 32, 48), (16, 4, 64, 16))
world_b = ((8, 12, 72, 8), (16, 4, 8, 72))
assert all(sum(arm) == 100 for world in (world_a, world_b) for arm in world)
record = observed(world_a)
assert record == observed(world_b)
(c_yes, c_no, c_missing), (t_yes, t_no, t_missing) = record
respondent_gain = 100 * (t_yes / (t_yes + t_no) - c_yes / (c_yes + c_no))
assert respondent_gain == 40
assert effect(world_a) == 40 and effect(world_b) == -56

# Enumerate every integer completion of the observed masses on this grid.
compatible = set()
for c_hidden in range(c_missing + 1):
    for t_hidden in range(t_missing + 1):
        compatible.add(t_yes + t_hidden - c_yes - c_hidden)
assert compatible == set(range(-72, 89))

print(f'Identical observable arm distributions (success, failure, missing): {record}')
print(f'Response rate in each arm: {100 - c_missing}%')
print(f'Respondent-only gain in both worlds: {respondent_gain:+.0f} percentage points')
print(f'Population gain in world A: {effect(world_a):+.0f} percentage points')
print(f'Population gain in world B: {effect(world_b):+.0f} percentage points')
print(f'Sharp population-effect bounds: [{min(compatible):+d}, {max(compatible):+d}] percentage points')
print('Randomization and replication of the same feedback process cannot distinguish the worlds.')
