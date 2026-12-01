from statistics import mean

# Four synthetic plot types with equal weight and yield in [0, 10].
# Each row gives the observed group and observed harvest yield.
records = [(0, 3), (0, 5), (1, 7), (1, 9)]

# Each pair gives yield under standard practice and under the candidate.
benefit = [(3, 7), (5, 9), (3, 7), (5, 9)]
harm = [(3, 0), (5, 0), (10, 7), (10, 9)]

def observed(world):
    return [(group, pair[group]) for (group, _), pair in zip(records, world)]

def effect(world):
    return mean(y1 - y0 for y0, y1 in world)

for world in (benefit, harm):
    assert all(0 <= y <= 10 for pair in world for y in pair)
    assert observed(world) == records

contrast = mean(y for group, y in records if group == 1) - mean(y for group, y in records if group == 0)
lower = mean(y - 10 if group else -y for group, y in records)
upper = mean(y if group else 10 - y for group, y in records)
assert contrast == 4 and effect(benefit) == 4 and effect(harm) == -3
assert (lower, upper) == (-3, 7)
print('Observed yield records are identical in both worlds:', records)
print(f'Observed candidate-minus-standard contrast: {contrast:+g}')
print(f'True mean causal effect in benefit world: {effect(benefit):+g}')
print(f'True mean causal effect in harm world: {effect(harm):+g}')
print(f'Sharp causal-effect bounds from these records and the yield range alone: [{lower:+g}, {upper:+g}]')
