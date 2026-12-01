from collections import Counter
from fractions import Fraction

# Synthetic records: group, actual policy, outcome without policy, outcome with policy.
# Each cell contains 100 students. Only the unobserved outcomes differ by world.
def make_world(missing_focal):
    rows = []
    for group, policy, observed_successes, missing_successes in (
        ('focal', 0, 40, missing_focal[0]),
        ('focal', 1, 60, missing_focal[1]),
        ('reference', 0, 70, 70),
        ('reference', 1, 70, 70),
    ):
        for i in range(100):
            observed = int(i < observed_successes)
            missing = int(i < missing_successes)
            y0, y1 = (observed, missing) if policy == 0 else (missing, observed)
            rows.append((group, policy, y0, y1))
    return rows


def observed_table(rows):
    return Counter((g, a, (y0, y1)[a]) for g, a, y0, y1 in rows)


def observed_rate(table, group, policy):
    yes = table[group, policy, 1]
    return Fraction(yes, yes + table[group, policy, 0])


def causal_gap(rows, policy):
    rates = {}
    for group in ('focal', 'reference'):
        outcomes = [row[2 + policy] for row in rows if row[0] == group]
        rates[group] = Fraction(sum(outcomes), len(outcomes))
    return rates['reference'] - rates['focal']


closes = make_world((60, 40))
widens = make_world((20, 80))
table = observed_table(closes)
assert table == observed_table(widens)
print('Exact equality of all observed group-policy-outcome counts across 400 records.')
observed_gaps = []
for policy in (0, 1):
    focal = observed_rate(table, 'focal', policy)
    reference = observed_rate(table, 'reference', policy)
    observed_gaps.append(reference - focal)
    print(f'Observed policy={policy}: focal={focal:.0%}, reference={reference:.0%}')
naive = observed_gaps[0] - observed_gaps[1]
assert naive == Fraction(1, 5)
print(f'Observed disparity reduction: {100 * naive} percentage points')
for label, rows, expected in (
    ('Closes', closes, Fraction(1, 5)),
    ('Widens', widens, Fraction(-1, 5)),
):
    gap_off, gap_on = (causal_gap(rows, a) for a in (0, 1))
    reduction = gap_off - gap_on
    assert reduction == expected
    print(f'{label} world: all-off gap={gap_off:.0%}, all-on gap={gap_on:.0%}; causal disparity reduction={100 * reduction} percentage points')
