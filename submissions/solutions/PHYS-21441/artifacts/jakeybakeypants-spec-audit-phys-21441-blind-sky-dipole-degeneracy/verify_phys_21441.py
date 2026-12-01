from fractions import Fraction as F

# Example Auger-only air-shower sample with zenith angles at most 60 degrees.
# Use a conservative integer upper bound on the site latitude in degrees.
latitude_upper = -35
zenith_limit = 60
max_declination_upper = latitude_upper + zenith_limit
cap_declination = 30
assert max_declination_upper < cap_declination

# z = sin(declination), so the cap starts at exactly z = 1/2.
# The cap is outside the exposure at every right ascension.
cap_z = F(1, 2)
# Each row gives lower z, upper z, isotropic intensity, alternative intensity.
rows = [
    (F(-1), cap_z, F(1), F(1)),
    (cap_z, F(3, 4), F(1), F(1, 2)),
    (F(3, 4), F(1), F(1), F(3, 2)),
]
assert rows[0][0] == -1 and rows[-1][1] == 1
assert all(a[1] == b[0] for a, b in zip(rows, rows[1:]))
assert all(lo < hi and i0 > 0 and i1 > 0 for lo, hi, i0, i1 in rows)

# The integral of the absolute intensity difference over a superset
# of the exposed sky, divided by the common azimuth factor 2*pi.
visible_difference = sum(
    max(F(0), min(hi, cap_z) - lo) * abs(i0 - i1)
    for lo, hi, i0, i1 in rows
)
assert visible_difference == 0
# The integrals below omit the same azimuth factor 2*pi.
total = [sum((hi - lo) * row[j] for row in rows for lo, hi in [row[:2]]) for j in (2, 3)]
first_moment = [sum((hi**2 - lo**2) * row[j] / 2 for row in rows for lo, hi in [row[:2]]) for j in (2, 3)]
dipole_z = [3 * m / t for m, t in zip(first_moment, total)]
assert total == [F(2), F(2)]
assert dipole_z == [F(0), F(3, 64)]
print(f'Maximum visible declination <= {max_declination_upper} degrees; changed sky starts at {cap_declination} degrees.')
print(f'Intensity difference on the exposed sky: {visible_difference} exactly, for any exposure within this footprint.')
print(f'Full-sky flux divided by 2*pi: {total[0]} versus {total[1]}.')
print(f'Full-sky axial dipole: {dipole_z[0]} versus {dipole_z[1]} ({100 * dipole_z[1]} percent).')
