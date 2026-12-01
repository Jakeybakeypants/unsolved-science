ROSTER_SIZE = 100
MISSING = 40
THRESHOLD = 60
OBSERVED = ((65,) * 30 + (45,) * 30, (65,) * 20 + (45,) * 40)
MISSING_HIGH_TOTAL = 40


def complete(a_missing_high):
    counts = (a_missing_high, MISSING_HIGH_TOTAL - a_missing_high)
    return tuple(rows + (65,) * high + (45,) * (MISSING - high)
                 for rows, high in zip(OBSERVED, counts))


def visible(world):
    return tuple((len(district), district[:len(rows)])
                 for district, rows in zip(world, OBSERVED))


def high_count(rows):
    return sum(hours >= THRESHOLD for hours in rows)


def district_gap(world):
    a, b = map(high_count, world)
    return a - b


worlds = [complete(k) for k in range(MISSING + 1)]
expected_view = tuple((ROSTER_SIZE, rows) for rows in OBSERVED)
assert all(visible(world) == expected_view for world in worlds)
assert all(sum(map(high_count, world)) == 90 for world in worlds)
gaps = [district_gap(world) for world in worlds]
assert (min(gaps), max(gaps)) == (-30, 50)
assert district_gap(worlds[15]) == 0
respondent_rates = [100 * high_count(rows) / len(rows) for rows in OBSERVED]
a, b = respondent_rates
print(f'Same observed records in every completion: 60 of 100 responses per district.')
print(f'Reproducible respondent rates: A={a:.2f}%, B={b:.2f}%; gap={a-b:+.2f} percentage points.')
print('Same independently stipulated prefecture-wide prevalence: 90 of 200 (45%).')
for label, world in [('Negative endpoint', worlds[0]), ('Positive endpoint', worlds[-1])]:
    a, b = map(high_count, world)
    print(f'{label}: population A={a}%, B={b}%; gap={a-b:+d} percentage points.')
print(f'Sharp population gap bounds: [{min(gaps)}, {max(gaps)}] percentage points, including zero.')
