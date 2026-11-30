from fractions import Fraction as F
from itertools import product

# T is randomized candidate exposure; C is a perceptible cue that reveals the arm.
# Y is binary. In this protocol C=T, so the two causes cannot be varied separately.
def joint_distribution(cause):
    table = {}
    for t, c, y in product((0, 1), repeat=3):
        p = F(1, 5) + F(2, 5) * cause(t, c)
        table[t, c, y] = F(1, 2) * (p if y else 1 - p) if c == t else F(0)
    assert sum(table.values()) == 1
    return table


def risk(table, arm):
    return sum(table[arm, c, 1] for c in (0, 1)) / sum(
        table[arm, c, y] for c, y in product((0, 1), repeat=2)
    )


candidate = lambda t, c: t
cue_only = lambda t, c: c
a, b = map(joint_distribution, (candidate, cue_only))
tv = sum(abs(a[k] - b[k]) for k in a) / 2
observed = tuple(risk(table, 1) - risk(table, 0) for table in (a, b))
fixed = tuple(F(2, 5) * (cause(1, 0) - cause(0, 0)) for cause in (candidate, cue_only))
assert tv == 0 and observed == (F(2, 5), F(2, 5)) and fixed == (F(2, 5), F(0))
print(f'Total variation distance between full observed distributions: {tv}')
print(f'Randomized exposure risk difference: candidate={observed[0]}, cue-only={observed[1]}')
print(f'Exposure risk difference with cue held fixed: candidate={fixed[0]}, cue-only={fixed[1]}')
