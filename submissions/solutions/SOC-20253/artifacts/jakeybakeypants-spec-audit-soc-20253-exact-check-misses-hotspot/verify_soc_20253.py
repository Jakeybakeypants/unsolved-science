from fractions import Fraction


def make_world(north_missing_positives, south_missing_positives):
    rows = []
    for region, reported_positives, missing_positives in (
        ('north', 15, north_missing_positives),
        ('south', 5, south_missing_positives),
    ):
        for site in range(100):
            reported = site < 20
            positive = site < reported_positives if reported else site - 20 < missing_positives
            rows.append((region, site, reported, int(positive)))
    return tuple(rows)


def observable(world):
    return tuple((region, site, reported, value if reported else None)
                 for region, site, reported, value in world)


def contrast(rows, reports_only):
    rates = {}
    for region in ('north', 'south'):
        values = [value for name, site, reported, value in rows
                  if name == region and (reported or not reports_only)]
        rates[region] = Fraction(sum(values), len(values))
    return rates['north'] - rates['south']


north_hotspot = make_world(80, 0)
south_hotspot = make_world(0, 80)
records = observable(north_hotspot)
assert records == observable(south_hotspot)
reported_gap = contrast(records, True)
upper = contrast(north_hotspot, False)
lower = contrast(south_hotspot, False)
feasible_gaps = {Fraction(15 + n - 5 - s, 100)
                 for n in range(81) for s in range(81)}
assert reported_gap == Fraction(1, 2)
assert (min(feasible_gaps), max(feasible_gaps)) == (lower, upper)
assert (lower, upper) == (Fraction(-7, 10), Fraction(9, 10))
print('Identical observable records in both worlds:', len(records))
print('Reporting coverage in each region:', Fraction(20, 100))
print('Exact north minus south contrast among reports:', reported_gap)
print('Exact population contrast in north-hotspot world:', upper)
print('Exact population contrast in south-hotspot world:', lower)
print('Sharp population contrast bounds:', lower, 'to', upper)
print('Distinct compatible population contrasts:', len(feasible_gaps))
