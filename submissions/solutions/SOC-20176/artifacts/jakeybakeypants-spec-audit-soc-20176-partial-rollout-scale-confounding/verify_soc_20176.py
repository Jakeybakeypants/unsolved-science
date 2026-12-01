from fractions import Fraction

# Each key records platform access for two connected communities.
# Each value records their verified outcomes, in units out of 100.
observed = {(0, 0): (60, 60), (1, 0): (80, 50), (0, 1): (50, 80)}
worlds = {
    'complementarity': {**observed, (1, 1): (90, 90)},
    'capacity contention': {**observed, (1, 1): (40, 40)},
}

# Both stages can use the same observable support, even if the confirmation
# stage independently randomizes which community receives platform access.
confirmation_design = {(0, 0): Fraction(1, 2), (1, 0): Fraction(1, 4), (0, 1): Fraction(1, 4)}

def observable_distribution(world):
    return {(assignment, world[assignment]): weight for assignment, weight in confirmation_design.items()}

first, second = worlds.values()
assert observable_distribution(first) == observable_distribution(second)
baseline_total = sum(observed[(0, 0)])
partial_total = sum(observed[(1, 0)])
partial_gain = partial_total - baseline_total
pilot_access_gap = observed[(1, 0)][0] - observed[(1, 0)][1]
assert partial_total == sum(observed[(0, 1)])
assert (pilot_access_gap, partial_gain) == (30, 10)
print('Both worlds have exactly the same observable distribution, including randomized assignment.')
print(f'Partial rollout: access-group gap {pilot_access_gap:+d} points, pair-wide gain {partial_gain:+d} units.')

full_rollout_effects = {}
for name, world in worlds.items():
    full_total = sum(world[(1, 1)])
    gain = full_total - baseline_total
    full_rollout_effects[name] = gain
    percent_change = Fraction(100 * gain, baseline_total)
    print(f'{name}: full-rollout total {full_total}, effect {gain:+d} units ({float(percent_change):+.2f}%).')

assert full_rollout_effects == {'complementarity': 60, 'capacity contention': -40}
print('Identical pilot evidence permits opposite signs for the full-rollout effect.')
