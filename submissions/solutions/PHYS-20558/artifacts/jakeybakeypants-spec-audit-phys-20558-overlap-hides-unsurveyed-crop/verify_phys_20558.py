from fractions import Fraction


def footprint(start):
    return {(x, y) for x in range(start, start + 10) for y in range(10)}


field = {(x, y) for x in range(100) for y in range(10)}
plans = {
    'nonoverlapping': [footprint(x) for x in range(0, 100, 10)],
    'overlapping': [footprint(x) for x in range(10)],
}
results = {}
for name, frames in plans.items():
    surveyed = set().union(*frames)
    assert surveyed <= field
    summed_ratio = Fraction(sum(map(len, frames)), len(field))
    unique_ratio = Fraction(len(surveyed), len(field))
    results[name] = (summed_ratio, unique_ratio)
    print(f'{name}: {len(frames)} frames, summed footprint ratio = {summed_ratio}, unique field coverage = {unique_ratio}')

assert results['nonoverlapping'] == (1, 1)
assert results['overlapping'] == (1, Fraction(19, 100))

frames = plans['overlapping']
surveyed = set().union(*frames)
healthy_world = set()
affected_world = field - surveyed


def observations(affected):
    return tuple(tuple((cell, cell in affected) for cell in sorted(frame)) for frame in frames)


assert observations(healthy_world) == observations(affected_world)
p0 = Fraction(len(healthy_world), len(field))
p1 = Fraction(len(affected_world), len(field))
assert (p0, p1) == (0, Fraction(81, 100))
print(f'Identical georeferenced observations; field-wide affected fractions: {p0} and {p1}')
print(f'Any common point estimate has worst-case absolute error at least {(p1 - p0) / 2} (40.5 percentage points)')
