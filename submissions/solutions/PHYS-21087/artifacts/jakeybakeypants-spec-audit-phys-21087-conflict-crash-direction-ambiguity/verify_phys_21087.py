from fractions import Fraction


def crash_rate(row):
    crashes, noncrashes = row
    return Fraction(crashes, crashes + noncrashes)


def margins(table):
    return tuple(sum(row) for row in table), tuple(map(sum, zip(*table)))


def auc_high_conflict_first(table):
    (low_crashes, low_noncrashes), (high_crashes, high_noncrashes) = table
    wins = high_crashes * low_noncrashes
    ties = low_crashes * low_noncrashes + high_crashes * high_noncrashes
    pairs = (low_crashes + high_crashes) * (low_noncrashes + high_noncrashes)
    return Fraction(2 * wins + ties, 2 * pairs)


def brier_score(table, predictions):
    loss = sum(
        crashes * (1 - prediction) ** 2 + noncrashes * prediction ** 2
        for (crashes, noncrashes), prediction in zip(table, predictions)
    )
    return loss / sum(sum(row) for row in table)


# Rows are low and high conflict strata of equal exposure.
# Columns count observation units with and without a crash.
positive = ((1, 99), (9, 91))
negative = ((9, 91), (1, 99))
predictions = (Fraction(1, 100), Fraction(9, 100))
assert margins(positive) == margins(negative) == ((100, 100), (10, 190))
print('Identical exact margins (stratum totals, outcome totals):', margins(positive))
print('Identical observed and predicted overall crash rate:', sum(predictions) / 2)

for label, table, expected_difference, expected_auc, expected_brier in (
    ('Positive association', positive, Fraction(2, 25), Fraction(27, 38), Fraction(459, 10000)),
    ('Negative association', negative, Fraction(-2, 25), Fraction(11, 38), Fraction(523, 10000)),
):
    low_rate, high_rate = map(crash_rate, table)
    difference = high_rate - low_rate
    auc = auc_high_conflict_first(table)
    brier = brier_score(table, predictions)
    observed_crashes = sum(row[0] for row in table)
    predicted_crashes = sum(sum(row) * prediction for row, prediction in zip(table, predictions))
    assert observed_crashes == predicted_crashes == 10
    assert (difference, auc, brier) == (expected_difference, expected_auc, expected_brier)
    print(f'{label}: low rate={low_rate}, high rate={high_rate}, high minus low={difference}, AUROC={auc}, Brier={brier}')

baseline = brier_score(positive, (Fraction(1, 20), Fraction(1, 20)))
assert baseline == brier_score(negative, (Fraction(1, 20), Fraction(1, 20))) == Fraction(19, 400)
assert brier_score(positive, predictions) < baseline < brier_score(negative, predictions)
print('Constant base-rate Brier score in both datasets:', baseline)
print('The same exactly aggregate-calibrated predictor beats the baseline in one dataset and loses in the other.')
