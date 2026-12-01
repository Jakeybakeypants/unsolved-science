from collections import Counter
from fractions import Fraction
from itertools import combinations

CHILDREN = range(8)
# Each additive-score group has eight children and three baseline M successes.
BASE = frozenset(range(3))
NESTED = frozenset(range(5))
DISJOINT = frozenset(range(3, 8))


def make_panel(post_by_a):
    return [(a, int(i in BASE), int(i in post_by_a[a]))
            for a in (0, 1) for i in CHILDREN]


def wave_tables(panel):
    return tuple(tuple(sorted(Counter((row[0], row[t]) for row in panel).items()))
                 for t in (1, 2))


def acquisition(panel, a):
    followups = [m1 for group, m0, m1 in panel if group == a and m0 == 0]
    return Fraction(sum(followups), len(followups))


def contrast(panel):
    return acquisition(panel, 1) - acquisition(panel, 0)


x = make_panel((NESTED, DISJOINT))
y = make_panel((DISJOINT, NESTED))
assert wave_tables(x) == wave_tables(y)
print('Identical exact wave tables, keyed by (additive score, multiplicative score):')
for wave, table in enumerate(wave_tables(x)):
    print(f'  Wave {wave}: {dict(table)}')
for label, panel in (('X', x), ('Y', y)):
    net = Fraction(sum(m1 - m0 for _, m0, m1 in panel), len(panel))
    print(f'Panel {label}: net M score change = {net}; acquisition A=0: '
          f'{acquisition(panel, 0)}; acquisition A=1: {acquisition(panel, 1)}; '
          f'contrast A=1 minus A=0: {contrast(panel)}')

# Exhaust every allocation of the five follow-up successes in each group.
choices = [frozenset(ids) for ids in combinations(CHILDREN, 5)]
bounds = {contrast(make_panel((p, q))) for p in choices for q in choices}
assert len(choices) ** 2 == 3136
assert min(bounds) == contrast(y) == Fraction(-3, 5)
assert max(bounds) == contrast(x) == Fraction(3, 5)
print(f'Sharp contrast bounds over {len(choices) ** 2} compatible panels: '
      f'[{min(bounds)}, {max(bounds)}]')
