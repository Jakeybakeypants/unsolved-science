from collections import Counter
from fractions import Fraction

AXES = ('capital', 'votes', 'profit', 'liquidation')


def company(capital, votes):
    # One direct German taxpayer, no related holdings. Economic rights
    # follow capital; a different share-class vote weight can change votes.
    return (capital, votes, capital, capital)


def marginal_report(rows):
    return tuple(tuple(sorted(Counter(col).items())) for col in zip(*rows))


def control_rate(rows):
    return Fraction(sum(any(right > 50 for right in row) for row in rows), len(rows))


def marginal_only_rate(report):
    # The largest single-right rate need not equal the any-right rate.
    return max(Fraction(sum(n for right, n in col if right > 50), sum(n for _, n in col)) for col in report)


aligned = [company(60, 60)] * 50 + [company(40, 40)] * 50
crossed = [company(60, 40)] * 50 + [company(40, 60)] * 50
report = marginal_report(aligned)
assert report == marginal_report(crossed)
for axis, col in zip(AXES, report):
    print(f'{axis}: identical percentage-share histogram {dict(col)}')

shortcut = marginal_only_rate(report)
a, b = control_rate(aligned), control_rate(crossed)
assert shortcut == a == Fraction(1, 2) and b == 1
print(f'Marginal-only reported control rate in both cohorts: {shortcut:.0%}')
print(f'Case-level control rate: aligned {a:.0%}, crossed {b:.0%}')
print(f'Shortcut error on crossed cohort: {100 * (b - shortcut):.0f} percentage points')

rates = set()
for overlap in range(51):
    rows = ([company(60, 60)] * overlap + [company(60, 40)] * (50 - overlap)
            + [company(40, 60)] * (50 - overlap) + [company(40, 40)] * overlap)
    assert marginal_report(rows) == report
    rates.add(control_rate(rows))
assert rates == {Fraction(i, 100) for i in range(50, 101)}
print(f'Same marginals permit {len(rates)} distinct control rates: {min(rates):.0%} to {max(rates):.0%}')
print(f'Any single marginal-only estimate has worst-case error at least {50 * (b - a):.0f} percentage points')
