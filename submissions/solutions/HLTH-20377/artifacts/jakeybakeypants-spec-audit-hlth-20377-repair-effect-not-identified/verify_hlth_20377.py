from fractions import Fraction as F

# Synthetic witness for the written criterion, not a live verifier test.
# Rows are equally common hidden risk strata. Columns are repairs A and B.
# Each stratum has 1,000 patients, with both repairs represented.
allocation = ((900, 100), (100, 900))
worlds = {
    'World 1': ((10, 30), (10, 30)),
    'World 2': ((5, 3), (55, 33)),
}


def observed_table(risks):
    table = {}
    for a in range(2):
        total = sum(row[a] for row in allocation)
        events = sum(F(allocation[u][a] * risks[u][a], 100) for u in range(2))
        assert events.denominator == 1
        table[a, 1] = int(events)
        table[a, 0] = total - int(events)
    return table


def brier(table, prediction):
    return sum(n * (prediction[a] - y)**2 for (a, y), n in table.items()) / sum(table.values())


tables = [observed_table(risks) for risks in worlds.values()]
assert tables[0] == tables[1] == {(0, 1): 100, (0, 0): 900, (1, 1): 300, (1, 0): 700}
print('Both worlds have the same observable table: A 100/1000, B 300/1000 recurrences.')
baseline = (F(1, 5), F(1, 5))
model = (F(1, 10), F(3, 10))
for (name, risks), table in zip(worlds.items(), tables):
    baseline_score = brier(table, baseline)
    model_score = brier(table, model)
    assert model_score == F(15, 100) < baseline_score == F(16, 100)
    intervention = tuple(F(sum(row[a] for row in risks), 200) for a in range(2))
    effect = intervention[1] - intervention[0]
    assert effect == (F(1, 5) if name == 'World 1' else -F(3, 25))
    regret_a = intervention[0] - min(intervention)
    print(f'{name}: baseline Brier {float(baseline_score):.3f}; model Brier {float(model_score):.3f}; '
          f'population recurrence if all get A/B: {float(intervention[0]):.0%}/{float(intervention[1]):.0%}; '
          f'B minus A: {100 * float(effect):+.0f} percentage points; '
          f'excess risk from choosing A: {100 * float(regret_a):.0f} percentage points')
