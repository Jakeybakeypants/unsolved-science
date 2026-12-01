from math import fsum, isclose

RATED_MW = 3.0
HOURS = (4380, 4380)
DEMAND_MW = (2.5, 0.5)


def turbine_mw(speed):
    if speed < 3 or speed >= 25:
        return 0.0
    if speed >= 12:
        return RATED_MW
    return RATED_MW * (speed**3 - 3**3) / (12**3 - 3**3)


def annual_mwh(power):
    return fsum(hours * mw for hours, mw in zip(HOURS, power, strict=True))


def metrics(wind):
    available = tuple(map(turbine_mw, wind))
    served = tuple(min(p, d) for p, d in zip(available, DEMAND_MW, strict=True))
    gross = annual_mwh(available)
    delivered = annual_mwh(served)
    return gross, delivered, gross - delivered, annual_mwh(DEMAND_MW) - delivered


def strict_win(candidate, baseline, metric):
    return candidate[metric] > baseline[metric]


# Each option installs one identical turbine on the same isolated grid.
# The two blocks represent equal numbers of high-load and low-load hours.
# There is no storage or export; available wind above load is curtailed.
baseline = metrics((12, 2))
candidate = metrics((6, 12))
for label, b, c in zip(('Gross potential', 'Load served', 'Curtailment', 'Unserved load'), baseline, candidate, strict=True):
    print(f'{label}: baseline={b:,.0f} MWh, candidate={c:,.0f} MWh')
for metric, label in enumerate(('gross potential', 'load served')):
    change = 100 * (candidate[metric] / baseline[metric] - 1)
    print(f'Strict win by {label}: {strict_win(candidate, baseline, metric)} ({change:+.2f}%)')
assert all(isclose(x, y) for x, y in zip(baseline, (13140, 10950, 2190, 2190), strict=True))
assert all(isclose(x, y) for x, y in zip(candidate, (14600, 3650, 10950, 9490), strict=True))
assert strict_win(candidate, baseline, 0) and not strict_win(candidate, baseline, 1)
assert candidate[2] > baseline[2] and candidate[3] > baseline[3]
