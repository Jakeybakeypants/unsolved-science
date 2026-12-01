from fractions import Fraction


def cohort(on_time, late, no_access):
    # Each row contains the applicable deadline, follow-up day, and access day.
    # None means no access was granted through the follow-up day.
    return [(20, 60, 10)] * on_time + [(20, 60, 30)] * late + [(20, 60, None)] * no_access


def rates(rows):
    assert all(deadline <= followup and (day is None or 0 <= day <= followup)
               for deadline, followup, day in rows)
    timely = sum(day is not None and day <= deadline for deadline, _, day in rows)
    granted = sum(day is not None for _, _, day in rows)
    return Fraction(timely, granted), Fraction(timely, len(rows))


before = rates(cohort(60, 40, 0))
after = rates(cohort(45, 5, 50))
changes = tuple(new - old for old, new in zip(before, after))
assert before == (Fraction(3, 5), Fraction(3, 5))
assert after == (Fraction(9, 10), Fraction(9, 20))
assert changes == (Fraction(3, 10), Fraction(-3, 20))

for label, old, new, change in zip(
    ('Among grants observed by follow-up', 'Among all eligible filings'),
    before, after, changes
):
    print(f'{label}: {float(old):.0%} to {float(new):.0%}; {float(100 * change):+.0f} percentage points')
print('Direction reverses on identical records. Every filing was observed past its deadline.')
