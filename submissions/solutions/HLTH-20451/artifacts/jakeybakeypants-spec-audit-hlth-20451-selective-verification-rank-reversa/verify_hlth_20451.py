from random import Random

# Block columns: count, reference label available, baseline flag,
# candidate flag, true label in world A, true label in world B.
blocks = [
    (70, True, 1, 1, 1, 1),
    (20, True, 0, 1, 1, 1),
    (10, True, 0, 0, 1, 1),
    (10, True, 1, 1, 0, 0),
    (20, True, 1, 0, 0, 0),
    (70, True, 0, 0, 0, 0),
    (100, False, 0, 1, 1, 0),
    (100, False, 1, 0, 0, 1),
    (600, False, 0, 0, 0, 0),
]
rows = [row for count, *row in blocks for _ in range(count)]
Random(20451).shuffle(rows)


def observed(world):
    return [(b, c, row[world] if seen else None)
            for row in rows for seen, b, c in [row[:3]]]


def recall(records, flag_column):
    positives = [record for record in records if record[2] == 1]
    return sum(record[flag_column] for record in positives) / len(positives)


public_a, public_b = observed(3), observed(4)
assert public_a == public_b
assert sum(b for b, c, y in public_a) == sum(c for b, c, y in public_a) == 200
b_obs, c_obs = recall(public_a, 0), recall(public_a, 1)
assert (b_obs, c_obs) == (0.70, 0.90)
print('Identical public records: 1000 deaths, 200 labeled, 200 flags per rule')
print(f'Public labeled-case recall: baseline {b_obs:.0%}, candidate {c_obs:.0%}')
for world, name, expected in [(3, 'A', (0.35, 0.95)), (4, 'B', (0.85, 0.45))]:
    full = [(row[1], row[2], row[world]) for row in rows]
    assert sum(record[2] for record in full) == 200
    b_full, c_full = recall(full, 0), recall(full, 1)
    assert (b_full, c_full) == expected
    print(f'World {name} recall across all eligible deaths: baseline {b_full:.0%}, candidate {c_full:.0%}; candidate margin {100 * (c_full - b_full):+.0f} percentage points')
