from fractions import Fraction as F

# A normalized triangular phase coordinate is uniform over one period.
# Applying a piecewise-linear quantile curve to it gives a continuous tide.
SYMMETRIC = ((F(0), F(-1)), (F(1), F(1)))
ASYMMETRIC = ((F(0), F(-1)), (F(1, 4), F(-7, 8)),
              (F(1, 2), F(1, 4)), (F(1), F(1)))


def at_quantile(curve, q):
    for (p0, z0), (p1, z1) in zip(curve, curve[1:]):
        if p0 <= q <= p1:
            return z0 + (z1 - z0) * (q - p0) / (p1 - p0)
    raise ValueError('Quantile outside curve')


def inundation_fraction(curve, elevation):
    for (p0, z0), (p1, z1) in zip(curve, curve[1:]):
        if z0 <= elevation <= z1:
            return 1 - (p0 + (p1 - p0) * (elevation - z0) / (z1 - z0))
    raise ValueError('Elevation outside tidal range')


def water_levels(curve, datum_offset, amplitude):
    return tuple((p, datum_offset + amplitude * z) for p, z in curve)


def predictions(curve):
    mean = sum((p1 - p0) * (z0 + z1) / 2
               for (p0, z0), (p1, z1) in zip(curve, curve[1:]))
    return mean, at_quantile(curve, F(1, 2))


# Both rules match every symmetric control: the normalized mean and median
# are zero, so scaling and shifting give the same prediction for any control.
assert predictions(SYMMETRIC) == (0, 0)
controls = [water_levels(SYMMETRIC, F(d, 4), F(a, 8))
            for d in range(-4, 5) for a in range(1, 17)]
max_gap = max(abs(mean - median) for mean, median in map(predictions, controls))
assert max_gap == 0
print(f'{len(controls)} symmetric controls: maximum elevation gap = {max_gap} m')

symmetric = water_levels(SYMMETRIC, F(0), F(2))
asymmetric = water_levels(ASYMMETRIC, F(0), F(2))
assert (symmetric[0][1], symmetric[-1][1]) == (asymmetric[0][1], asymmetric[-1][1]) == (-2, 2)
assert predictions(symmetric) == (0, 0)
mean, median = predictions(asymmetric)
assert (mean, median) == (0, F(1, 2))
assert inundation_fraction(asymmetric, mean) == F(5, 9)
assert inundation_fraction(asymmetric, median) == F(1, 2)
print('Matched pair: same mean water level (0 m) and tidal extrema (-2 m, 2 m)')
print(f'Asymmetric tide: mean-level rule = {mean} m, half-inundation rule = {median} m')
print(f'Exact elevation gap = {median - mean} m; inundation fractions = {inundation_fraction(asymmetric, mean)} vs {inundation_fraction(asymmetric, median)}')
print('Specification counterexample using illustrative forcing, not a test of a deployed verifier.')
