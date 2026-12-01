from fractions import Fraction


def mean(values):
    return Fraction(sum(values), len(values))


# Synthetic policy teams with a binary, independently scored decision outcome.
# Review access is self-selected. Each world specifies outcomes without and with access.
treated = (1,) * 60 + (0,) * 40
untreated = (1,) * 40 + (0,) * 60
worlds = {
    'beneficial': [(0, y, 1) for y in treated] + [(y, 1, 0) for y in untreated],
    'harmful': [(1, y, 1) for y in treated] + [(y, 0, 0) for y in untreated],
}


def observable(world):
    return tuple((access, y1 if access else y0) for y0, y1, access in world)


rows = observable(worlds['beneficial'])
assert rows == observable(worlds['harmful'])
with_review = mean([y for access, y in rows if access])
without_review = mean([y for access, y in rows if not access])
gap = with_review - without_review
assert gap == Fraction(1, 5)
print(f'Identical observed data in both worlds: {len(rows)} teams')
print(f'Observed success: {with_review:.0%} with review access and {without_review:.0%} without')
print(f'Observed gap: {100 * gap:+.0f} percentage points')
for name, world in worlds.items():
    effect = mean([y1 - y0 for y0, y1, _ in world])
    expected = Fraction(3, 5) if name == 'beneficial' else Fraction(-2, 5)
    assert effect == expected
    print(f'{name.capitalize()} world: true average effect {100 * effect:+.0f} percentage points')
