from fractions import Fraction


def mass_census(pairs):
    before = tuple(sorted(m for pair in pairs for m in pair))
    after = tuple(sorted(a + b for a, b in pairs))
    assert sum(before) == sum(after)
    return before, after


def major_fraction(pairs):
    ratios = [Fraction(min(a, b), max(a, b)) for a, b in pairs]
    return Fraction(sum(r >= Fraction(1, 3) for r in ratios), len(ratios))


# Each progenitor participates once. Each dry merger conserves stellar mass.
a = ((14, 4), (7, 6), (9, 11))
b = ((14, 6), (7, 11), (9, 4))
census_a = mass_census(a)
census_b = mass_census(b)
assert census_a == census_b
fa, fb = major_fraction(a), major_fraction(b)
assert (fa, fb) == (Fraction(2, 3), Fraction(1))
assert abs(fa - fb) == Fraction(1, 3)
print('Identical exact progenitor mass census:', census_a[0])
print('Identical exact remnant mass census:', census_a[1])
print('Conserved stellar mass in each history:', sum(census_a[0]))
for label, pairs, fraction in (('A', a, fa), ('B', b, fb)):
    ratios = ', '.join(str(Fraction(min(x, y), max(x, y))) for x, y in pairs)
    print(f'History {label}: mass ratios {ratios}; major-merger fraction {fraction}')
print('Exact discrepancy in major-merger fraction:', abs(fa - fb))
print('Minimum worst-case absolute error for any estimate from these censuses:', abs(fa - fb) / 2)
