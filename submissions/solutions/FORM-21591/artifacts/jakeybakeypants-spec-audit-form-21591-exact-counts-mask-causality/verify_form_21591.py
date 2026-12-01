from fractions import Fraction


def make_world(kind):
    rows = []
    for assigned in (0, 1):
        for j in range(50):
            baseline = int(j < 20)
            if kind == 'benefit':
                y0, y1 = int(j < 20), int(j < 35)
            elif kind == 'null':
                y0 = y1 = int(j < (35 if assigned else 20))
            elif kind == 'harm':
                y0 = int(j < (45 if assigned else 20))
                y1 = int(j < (35 if assigned else 10))
            else:
                raise ValueError(kind)
            rows.append((assigned, baseline, y0, y1))
    return rows


def observed(rows):
    return tuple((z, pre, y1 if z else y0) for z, pre, y0, y1 in rows)


def group_rate(table, group, column):
    values = [row[column] for row in table if row[0] == group]
    return Fraction(sum(values), len(values))


def main():
    names = ('benefit', 'null', 'harm')
    worlds = [make_world(name) for name in names]
    table = observed(worlds[0])
    assert all(observed(world) == table for world in worlds)
    pre_gap = group_rate(table, 1, 1) - group_rate(table, 0, 1)
    post_gap = group_rate(table, 1, 2) - group_rate(table, 0, 2)
    contrast = post_gap - pre_gap
    assert pre_gap == 0 and contrast == Fraction(3, 10)
    print(f'All three worlds have identical observed rows for {len(table)} students.')
    for z in (0, 1):
        print(f'Group {z}: baseline={group_rate(table, z, 1)}, follow-up={group_rate(table, z, 2)}')
    print(f'Exact difference in changes: {contrast}')
    effects = [Fraction(sum(y1 - y0 for _, _, y0, y1 in world), len(world)) for world in worlds]
    assert effects == [Fraction(3, 10), Fraction(0), Fraction(-1, 5)]
    for name, effect in zip(names, effects):
        print(f'True average causal effect in {name} world: {effect}')
    known = sum(y if z else -y for z, _, y in table)
    n1 = sum(z for z, _, _ in table)
    n0 = len(table) - n1
    lower = Fraction(known - n1, len(table))
    upper = Fraction(known + n0, len(table))
    assert (lower, upper) == (Fraction(-7, 20), Fraction(13, 20))
    print(f'Sharp effect bounds without assignment assumptions: [{lower}, {upper}]')


if __name__ == '__main__':
    main()
