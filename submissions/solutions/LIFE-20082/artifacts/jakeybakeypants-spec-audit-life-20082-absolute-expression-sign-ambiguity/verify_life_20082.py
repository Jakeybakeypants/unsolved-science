from fractions import Fraction
from math import log2


def read_probabilities(abundances):
    total = sum(abundances)
    return tuple(Fraction(value, total) for value in abundances)


baseline = (100, 200, 300, 400)
world_down = (50, 200, 300, 400)
world_up = tuple(4 * value for value in world_down)
p0, pd, pu = map(read_probabilities, (baseline, world_down, world_up))
fold_down = Fraction(world_down[0], baseline[0])
fold_up = Fraction(world_up[0], baseline[0])
relative_fold = pd[0] / p0[0]
depth = 19000
counts = lambda p: tuple(int(depth * value) for value in p)
assert pd == pu
assert fold_down < 1 < fold_up
assert relative_fold == Fraction(10, 19)
print('Expected baseline reads:', counts(p0))
print('Expected follow-up reads in down world:', counts(pd))
print('Expected follow-up reads in up world:  ', counts(pu))
print('Relative fold change in both worlds:', relative_fold)
print('Absolute per-cell fold changes:', fold_down, 'versus', fold_up)
print('Absolute log2 fold changes:', log2(fold_down), 'versus', log2(fold_up))
print('Joint read-count total variation: 0 at any fixed depths and replicate counts under independent multinomial sampling')
print('Maximum equal-prior sign accuracy from these counts alone: 50%')
