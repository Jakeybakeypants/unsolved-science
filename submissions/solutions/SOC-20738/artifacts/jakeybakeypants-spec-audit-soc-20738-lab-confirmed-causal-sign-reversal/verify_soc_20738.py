from fractions import Fraction as F
from itertools import product

B = (0, 1)
CELLS = tuple(product(B, repeat=4))


def state_prob(a, u):
    return F(1 + 2 * a + 6 * u, 10)


def task_prob(x, z, u):
    return F(7 + 10 * u - 4 * x + z, 20)


def bernoulli(value, p):
    return p if value else 1 - p


def confounded_cell(a, x, z, y):
    return sum(F(1, 8) * bernoulli(x, state_prob(a, u))
               * bernoulli(y, task_prob(x, z, u)) for u in B)


observed = {cell: confounded_cell(*cell) for cell in CELLS}


def conditional_task(a, x, z):
    return observed[a, x, z, 1] / sum(observed[a, x, z, y] for y in B)


def unconfounded_cell(a, x, z, y):
    p_x = sum(state_prob(a, u) for u in B) / 2
    return F(1, 4) * bernoulli(x, p_x) * bernoulli(y, conditional_task(a, x, z))


alternative = {cell: unconfounded_cell(*cell) for cell in CELLS}
assert sum(observed.values()) == sum(alternative.values()) == 1
assert all(p > 0 for p in observed.values())
max_gap = max(abs(observed[cell] - alternative[cell]) for cell in CELLS)
assert max_gap == 0
print(f'Maximum joint-probability gap across {len(CELLS)} observed cells: {max_gap}')


def lab_mean(table, z):
    return 2 * sum(table[a, x, z, 1] for a, x in product(B, repeat=2))


lab_effects = [lab_mean(table, 1) - lab_mean(table, 0)
               for table in (alternative, observed)]
assert lab_effects == [F(1, 20), F(1, 20)]
print(f'Randomized lab-condition effect in both worlds: {100 * float(lab_effects[0]):+.2f} percentage points')

for a, z in product(B, repeat=2):
    observed_contrast = conditional_task(a, 1, z) - conditional_task(a, 0, z)
    effect_unconfounded = observed_contrast
    effect_confounded = sum(task_prob(1, z, u) - task_prob(0, z, u) for u in B) / 2
    assert effect_unconfounded == F(9, 80)
    assert effect_confounded == -F(1, 5)
    print(f'Age stratum {a}, task condition {z}: observed X contrast {100 * float(observed_contrast):+.2f} pp; '
          f'effect of setting X: unconfounded {100 * float(effect_unconfounded):+.2f} pp, '
          f'confounded {100 * float(effect_confounded):+.2f} pp')

print('Exact agreement on observables and lab replication does not identify even the sign of the neural-state effect.')