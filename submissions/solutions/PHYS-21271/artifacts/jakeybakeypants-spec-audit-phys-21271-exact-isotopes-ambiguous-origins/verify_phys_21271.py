from fractions import Fraction

# Synthetic isotope inventories, not measurements from the cited paper.
# Each pool has H/C = 1/2. Isotope abundances are atom fractions in ppm.
TOTAL_C = 20_000_000
PPM = 1_000_000


def inventory(low_c_percent, low_d, high_d, low_c13, high_c13):
    counts = [0, 0, 0, 0]
    for percent, d_ppm, c13_ppm in (
        (low_c_percent, low_d, low_c13),
        (100 - low_c_percent, high_d, high_c13),
    ):
        c = TOTAL_C * percent // 100
        assert c % 2 == 0
        h = c // 2
        assert (h * d_ppm) % PPM == (c * c13_ppm) % PPM == 0
        d = h * d_ppm // PPM
        c13 = c * c13_ppm // PPM
        assert 0 < d < h and 0 < c13 < c
        for i, count in enumerate((h - d, d, c - c13, c13)):
            counts[i] += count
    return tuple(counts)


cases = (
    ('A', 80, 150, 400, 10950, 11200),
    ('B', 20, 120, 220, 10800, 11050),
)
observations = []
fractions = []
for label, low_percent, low_d, high_d, low_c13, high_c13 in cases:
    assert low_d < high_d and low_c13 < high_c13
    counts = inventory(low_percent, low_d, high_d, low_c13, high_c13)
    high_fraction = Fraction(100 - low_percent, 100)
    observations.append(counts)
    fractions.append(high_fraction)
    print(f'{label}: H1, D, C12, C13 = {counts}; enriched-source carbon = {high_fraction}')

assert observations[0] == observations[1] == (9_998_000, 2_000, 19_780_000, 220_000)
assert fractions[0] < Fraction(1, 2) < fractions[1]
h1, d, c12, c13 = observations[0]
print(f'Identical exact D/H1 = {Fraction(d, h1)}, C13/C12 = {Fraction(c13, c12)}, H/C = {Fraction(h1 + d, c12 + c13)}')
print(f'Enriched-source carbon fractions differ by {100 * (fractions[1] - fractions[0])} percentage points and give opposite majority conclusions.')
