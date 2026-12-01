def f1(predictions, labels):
    tp = sum(p and y for p, y in zip(predictions, labels))
    fp = sum(p and not y for p, y in zip(predictions, labels))
    fn = sum(not p and y for p, y in zip(predictions, labels))
    return 2 * tp / (2 * tp + fp + fn)


hours = 8
# Each score represents a separate candidate window in one hour of sleep.
# Scores are synthetic and do not represent clinical cutoffs.
scores = (3,) * 8 + (2,) * 2 + (0,) * 50
scores *= hours
proxy_labels = tuple(score >= 3 for score in scores)
# The submitted detector independently reproduces the label generator.
predictions = tuple(score > 2 for score in scores)
# Independent reference labels are not part of the screening input.
reference_a = tuple(score == 3 for score in scores)
reference_b = tuple(score == 2 for score in scores)

proxy_f1 = f1(predictions, proxy_labels)
assert proxy_f1 == 1
print(f'Windows: {len(scores)}; sleep hours: {hours}; screening F1 against proxy: {proxy_f1:.3f}')

predicted_rate = sum(predictions) / hours
reference_rates = []
for name, reference, expected_f1 in [('A', reference_a, 1), ('B', reference_b, 0)]:
    reference_f1 = f1(predictions, reference)
    reference_rate = sum(reference) / hours
    reference_rates.append(reference_rate)
    assert reference_f1 == expected_f1
    print(f'World {name}: reference F1={reference_f1:.3f}; predicted episodes/h={predicted_rate:.1f}; reference episodes/h={reference_rate:.1f}; absolute rate error={abs(predicted_rate - reference_rate):.1f}')

# The same screening inputs force any deterministic rate estimate to be
# the same in both worlds. The triangle inequality gives this bound.
lower_bound = abs(reference_rates[0] - reference_rates[1]) / 2
assert reference_rates == [8.0, 2.0]
assert lower_bound == 3
print(f'Worst-case absolute rate error from the shared screening inputs is at least {lower_bound:.1f} episodes/h.')
