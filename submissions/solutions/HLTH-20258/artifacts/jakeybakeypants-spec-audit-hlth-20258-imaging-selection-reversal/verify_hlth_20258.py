from fractions import Fraction

# Each group records (confirmed VTE, negative imaging, no imaging).
# Both groups have complete 30-day follow-up; imaging is perfect when performed.
observed = ((40, 160, 800), (60, 340, 600))


def observed_rates(row):
    positive, negative, untested = row
    return Fraction(positive, positive + negative), Fraction(positive, sum(row))


def complete(row, missed):
    positive, negative, untested = row
    assert 0 <= missed <= untested
    # Imaging preferentially selects higher-risk patients in both worlds.
    assert Fraction(missed, untested) < Fraction(positive, positive + negative)
    return positive, negative, missed, untested - missed


def project(row):
    positive, negative, missed, untested_noncase = row
    return positive, negative, missed + untested_noncase


def true_risk(row):
    return Fraction(row[0] + row[2], sum(row))


rates_a, rates_b = map(observed_rates, observed)
assert rates_a[0] > rates_b[0] and rates_a[1] < rates_b[1]
print(f'Observed positivity among imaged: A={float(rates_a[0]):.1%}, B={float(rates_b[0]):.1%}')
print(f'Observed confirmed cases among all: A={float(rates_a[1]):.1%}, B={float(rates_b[1]):.1%}')

deltas = []
for label, hidden in (('World 1', (80, 30)), ('World 2', (20, 60))):
    full = tuple(complete(row, missed) for row, missed in zip(observed, hidden, strict=True))
    assert tuple(map(project, full)) == observed
    a, b = map(true_risk, full)
    delta = a - b
    deltas.append(delta)
    print(f'{label}: identical observed counts; true risk A={float(a):.1%}, B={float(b):.1%}; A minus B={100 * float(delta):+.1f} percentage points')

assert deltas == [Fraction(3, 100), Fraction(-6, 100)]
print('PASS: the same observed data support opposite true risk rankings even when imaging selects higher-risk patients in both groups.')
