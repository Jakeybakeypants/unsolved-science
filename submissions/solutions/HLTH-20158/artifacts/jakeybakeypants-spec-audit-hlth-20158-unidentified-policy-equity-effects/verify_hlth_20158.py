from fractions import Fraction

# Each row gives current access, outcome without access, outcome with access, and count.
# A successful outcome is coded as 1. All rows describe the disadvantaged group.
common = [(1, 1, 1, 400), (1, 0, 0, 100)]
worlds = {
    'beneficial': common + [(0, 1, 1, 300), (0, 0, 1, 100), (0, 0, 0, 100)],
    'harmful': common + [(0, 1, 1, 100), (0, 1, 0, 200), (0, 0, 0, 200)],
}

def observed_table(rows):
    return tuple(sum(n for a, y0, y1, n in rows if a == access and (y1 if a else y0) == outcome) for access in (0, 1) for outcome in (0, 1))

tables = [observed_table(rows) for rows in worlds.values()]
assert tables[0] == tables[1] == (200, 300, 100, 400)
no_fail, no_success, yes_fail, yes_success = tables[0]
reference = Fraction(900, 1000)
current = Fraction(no_success + yes_success, sum(tables[0]))
plug_in = Fraction(yes_success, yes_fail + yes_success)
base_gap = reference - current
plug_in_gap = reference - plug_in
assert base_gap - plug_in_gap == Fraction(1, 10)
print('Identical observed counts in both worlds: no access (failure, success) = (200, 300); access = (100, 400).')
print(f'Status quo gap: {base_gap:.0%}; plug-in simulator rollout gap: {plug_in_gap:.0%}. Apparent improvement: {100 * (base_gap - plug_in_gap):.0f} percentage points.')
true_gaps = {}
for name, rows in worlds.items():
    rollout = Fraction(sum(n * y1 for a, y0, y1, n in rows), sum(n for a, y0, y1, n in rows))
    true_gaps[name] = reference - rollout
    print(f'{name}: true rollout success = {rollout:.0%}; true gap = {true_gaps[name]:.0%}; gap reduction = {100 * (base_gap - true_gaps[name]):+.0f} percentage points.')
assert true_gaps['beneficial'] < base_gap < true_gaps['harmful']
