from collections import Counter
from fractions import Fraction

A = 'philosophy of science'
B = 'history of science'


def agenda(blocks):
    rows = []
    start = 0
    for topic, minutes in blocks:
        rows.append((topic, start, start + minutes))
        start += minutes
    return rows


def screen(rows):
    return (
        Fraction(sum(topic == A for topic, _, _ in rows), len(rows)),
        Fraction(sum(end - start for topic, start, end in rows if topic == A), rows[-1][2]),
    )


def replay(rows):
    minute_map = {}
    for topic, start, end in rows:
        assert 0 <= start < end
        for minute in range(start, end):
            assert minute not in minute_map
            minute_map[minute] = topic
    assert set(minute_map) == set(range(len(minute_map)))
    row_counts = Counter(row[0] for row in rows)
    minute_counts = Counter(minute_map.values())
    return minute_map, (Fraction(row_counts[A], len(rows)), Fraction(minute_counts[A], len(minute_map)))


original = agenda([(A, 10)] * 9 + [(B, 60)] * 2)
resegmented = agenda([(A, 10)] * 9 + [(B, 10)] * 12)
original_minutes, original_replay = replay(original)
resegmented_minutes, resegmented_replay = replay(resegmented)
original_scores = screen(original)
resegmented_scores = screen(resegmented)
assert original_scores == original_replay == (Fraction(9, 11), Fraction(3, 7))
assert resegmented_scores == resegmented_replay == (Fraction(3, 7), Fraction(3, 7))
assert original_minutes == resegmented_minutes
half = Fraction(1, 2)
assert original_scores[0] > half > original_scores[1]
assert resegmented_scores[0] < half

print('Synthetic winter-school agenda: no claim about the actual event')
print(f'Original agenda: {A} has {original_scores[0]} of rows but {original_scores[1]} of scheduled minutes')
print(f'Resegmented agenda: {A} has {resegmented_scores[0]} of rows and {resegmented_scores[1]} of scheduled minutes')
print(f'All {len(original_minutes)} topic-labeled minutes are identical across representations')
print('Separate calculations agree exactly, yet the majority verdict reverses with either the unit or the row partition')
