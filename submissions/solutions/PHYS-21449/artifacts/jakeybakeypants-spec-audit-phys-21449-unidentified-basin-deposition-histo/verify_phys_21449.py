from math import isclose, sqrt

# Synthetic dated horizons for a basin column. Depth is in m and age is in ka.
calibration = ((0.0, 0.0), (100.0, 100.0))
held_out_depth, held_out_age, held_out_sigma = 50.0, 20.0, 2.0


def age_at(depth, midpoint_age):
    if depth <= 50.0:
        return midpoint_age * depth / 50.0
    return midpoint_age + (100.0 - midpoint_age) * (depth - 50.0) / 50.0


results = []
for midpoint_age in (20.0, 80.0):
    rmse = sqrt(sum((age_at(depth, midpoint_age) - age) ** 2
                    for depth, age in calibration) / len(calibration))
    upper_rate = 50.0 / midpoint_age
    lower_rate = 50.0 / (100.0 - midpoint_age)
    predicted_age = age_at(held_out_depth, midpoint_age)
    held_out_error = abs(predicted_age - held_out_age) / held_out_sigma
    assert isclose(rmse, 0.0)
    assert upper_rate > 0.0 and lower_rate > 0.0
    results.append((predicted_age, upper_rate, lower_rate, held_out_error))
    print(f'Anchor RMSE = {rmse:.1f} ka, midpoint age = {predicted_age:.1f} ka, '
          f'upper and lower rates = {upper_rate:.3f}, {lower_rate:.3f} m/ka, '
          f'held-out residual = {held_out_error:.1f} sigma')

first, second = results
assert first[0] + 60.0 == second[0]
assert first[1] > first[2] and second[1] < second[2]
assert first[3] == 0.0 and second[3] == 30.0
print('Identical anchor fit admits opposite changes in accumulation rate toward the present.')
print('The synthetic independent date separates the two histories by a 30-sigma residual.')
