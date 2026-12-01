from statistics import mean


def make_world(effect):
    rows = []
    for pair in range(40):
        for agreement in (0, 1):
            for year in (-2, -1, 0, 1):
                post = int(year == 1)
                baseline = 100 + pair % 10 + 5 * year
                noise = post * ((pair + agreement) % 5 - 2)
                untreated = baseline + noise + post * agreement * (20 - effect)
                treated = untreated + post * effect
                rows.append((pair, agreement, year, untreated, treated))
    return rows


def observed(rows):
    return [(pair, group, year, y1 if group else y0)
            for pair, group, year, y0, y1 in rows]


def did(panel, before, after):
    def cell(group, year):
        return mean(y for _, g, t, y in panel if g == group and t == year)
    return (cell(1, after) - cell(1, before)) - (cell(0, after) - cell(0, before))


def att(rows):
    return mean(y1 - y0 for _, group, year, y0, y1 in rows if group == 1 and year == 1)


positive = make_world(20)
negative = make_world(-20)
panel_a, panel_b = observed(positive), observed(negative)
assert len(panel_a) == len(panel_b) == 320
mismatches = sum(a != b for a, b in zip(panel_a, panel_b))
placebos = [did(panel_a, -2, -1), did(panel_a, -1, 0)]
post_estimate = did(panel_a, 0, 1)
effects = [att(positive), att(negative)]
assert mismatches == 0
assert placebos == [0, 0] and post_estimate == 20
assert effects == [20, -20]
print(f'Observed row mismatches: {mismatches} of {len(panel_a)}')
print(f'Pre-entry placebo differences-in-differences: {placebos}')
print(f'Post-entry difference-in-differences in both worlds: {post_estimate:+g} index points')
print(f'True post-entry effects on treated dyads: {effects[0]:+g}, {effects[1]:+g} index points')
print(f'Identical observed evidence permits a {abs(effects[0] - effects[1]):g}-point gap and opposite causal signs.')
