from random import Random

rng = Random(20863)
people = 128
week = range(7)
kept_days = [set(rng.sample(week, 4)) for _ in range(people)]


def make_week(meat_portion, intervention=False):
    return tuple(
        ((meat_portion if not intervention or day in kept else 0), 50)
        for kept in kept_days
        for day in week
    )


def frequency_trace(records):
    return tuple(meat > 0 for meat, other in records)


def metrics(records):
    return (
        sum(frequency_trace(records)),
        sum(meat for meat, other in records),
        sum(meat + other for meat, other in records),
    )


baseline = make_week(100)
reduction = make_week(100, True)
compensation = make_week(250, True)
b, r, c = map(metrics, (baseline, reduction, compensation))
assert frequency_trace(reduction) == frequency_trace(compensation)
assert b == (896, 89600, 134400)
assert r == (512, 51200, 96000)
assert c == (512, 128000, 172800)
assert r[0] == c[0] < b[0]
assert r[1] < b[1] < c[1]
assert r[2] < b[2] < c[2]

print('Illustrative fixed-seed benchmark: 128 people, one week')
print('Candidate meat-day traces are identical for all 896 person-days.')
for label, base, low, high in zip(
    ('meat-positive person-days', 'meat grams', 'all animal-product grams'),
    b, r, c,
):
    print(f'{label}: baseline={base}; reduction={low} ({low / base - 1:+.2%}); compensation={high} ({high / base - 1:+.2%})')
print('A lower-is-better meat-day score accepts both candidates, but the compensation candidate increases consumption by mass.')
