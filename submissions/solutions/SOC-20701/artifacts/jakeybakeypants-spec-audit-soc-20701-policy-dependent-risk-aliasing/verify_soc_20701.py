from collections import Counter
from fractions import Fraction


def population(high_untreated_events):
    # Each row is (risk group, outcome without intervention, outcome with intervention).
    low = [('low', int(i < 100), int(i < 100)) for i in range(500)]
    high = [('high', int(i < high_untreated_events), int(i < 50)) for i in range(500)]
    return low + high


def observe(rows):
    return [(group, int(group == 'high'), y1 if group == 'high' else y0)
            for group, y0, y1 in rows]


def observed_rates(data):
    return {g: Fraction(sum(y for group, _, y in data if group == g), 500)
            for g in ('low', 'high')}


def brier(data, predictions):
    return sum((predictions[g] - y) ** 2 for g, _, y in data) / len(data)


def loss(rows, intervene_high):
    # Illustrative decision loss, not a proposed legal proof threshold.
    total = 0
    for group, y0, y1 in rows:
        treated = intervene_high and group == 'high'
        total += 4 * (y1 if treated else y0) + int(treated)
    return Fraction(total, 4 * len(rows))


worlds = [population(50), population(400)]
logs = [observe(rows) for rows in worlds]
assert logs[0] == logs[1]
assert all(y1 <= y0 for rows in worlds for _, y0, y1 in rows)
print('Identical observed counts (group, intervention, outcome):', sorted(Counter(logs[0]).items()))
predictions = {'low': Fraction(1, 5), 'high': Fraction(1, 10)}
for label, rows, data in zip(('A', 'B'), worlds, logs):
    assert observed_rates(data) == predictions
    score = brier(data, predictions)
    assert score == Fraction(1, 8)
    untreated_risk = Fraction(sum(y0 for g, y0, _ in rows if g == 'high'), 500)
    losses = [loss(rows, False), loss(rows, True)]
    assert (losses[1] < losses[0]) == (label == 'B')
    assert (untreated_risk > Fraction(1, 4)) == (label == 'B')
    print(f'World {label}: observed high-group risk={float(predictions["high"]):.3f}, observed Brier={float(score):.3f}, untreated high-group risk={float(untreated_risk):.3f}')
    print(f'  Untreated risk exceeds 0.25: {untreated_risk > Fraction(1, 4)}; mean loss without/with high-group intervention: {float(losses[0]):.3f}/{float(losses[1]):.3f}')
