from datetime import date, timedelta


effective = date(2025, 7, 1)
base_judgment = date(2026, 1, 1)
pairs = []
for i in range(1, 101):
    offset = timedelta(days=i)
    judgment = base_judgment + offset
    application = judgment + timedelta(days=30)
    pairs.append(((effective - offset, judgment, application, False),
                  (effective + offset, judgment, application, True)))
rows = [row for pair in pairs for row in pair]


def judgment_proxy(row):
    return row[1] >= effective


def article_16_gate(row):
    return row[0] >= effective


proxy = [judgment_proxy(row) for row in rows]
oracle = [article_16_gate(row) for row in rows]
expected = [row[3] for row in rows]
assert oracle == expected
assert proxy == [judgment_proxy(row) for row in rows]
assert all(before[1:3] == after[1:3] and before[3] != after[3]
           for before, after in pairs)
assert len({before[1:3] for before, _ in pairs}) == len(pairs)
false_positives = sum(prediction and not label for prediction, label in zip(proxy, expected))
negatives = expected.count(False)
correct = sum(prediction == label for prediction, label in zip(proxy, expected))
assert (false_positives, negatives, correct) == (100, 100, 100)
print(f'Judgment-date proxy repeatability: {len(rows)}/{len(rows)} identical outputs')
print(f'Judgment-date proxy Article 16 accuracy: {correct}/{len(rows)}')
print(f'False positives among Article 16 exclusions: {false_positives}/{negatives}')
print(f'Filing-date gate accuracy: {len(rows)}/{len(rows)}')
print(f'Maximum deterministic accuracy using only judgment date, application date, and the shared effective date: {len(pairs)}/{len(rows)}')
