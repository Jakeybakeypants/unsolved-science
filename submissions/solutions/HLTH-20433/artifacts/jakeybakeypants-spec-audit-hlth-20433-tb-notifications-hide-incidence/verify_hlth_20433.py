from fractions import Fraction as F

# Two periods with equal population and duration. Incident counts are
# independent Poisson variables, and cases are independently reported.
# Poisson thinning gives a Poisson notification count with mean rate times
# reporting probability, so equal mean vectors imply equal joint laws.
falling = ((200, 100), (F(1, 2), F(4, 5)))
rising = ((200, 400), (F(1, 2), F(1, 5)))

def notification_means(world):
    incidence, reporting = world
    assert all(0 < p < 1 for p in reporting)
    return tuple(rate * p for rate, p in zip(incidence, reporting, strict=True))

def relative_change(world):
    incidence, _ = world
    return F(incidence[1], incidence[0]) - 1

def expected_mse(prediction, means):
    # For a Poisson count, expected squared error is mean plus squared bias.
    return sum(mu + (guess - mu) ** 2 for guess, mu in zip(prediction, means, strict=True)) / len(means)

means = notification_means(falling)
assert means == notification_means(rising) == (100, 80)
fall_change = relative_change(falling)
rise_change = relative_change(rising)
assert fall_change == F(-1, 2) and rise_change == 1

# The candidate reports the falling-world simulation. The comparator
# carries the first-period expected notification count forward.
candidate = notification_means(falling)
baseline = (means[0], means[0])
candidate_loss = expected_mse(candidate, means)
baseline_loss = expected_mse(baseline, means)
assert candidate_loss == 90 and baseline_loss == 290

# Under identical observation laws, the triangle inequality bounds the
# maximum of the two expected absolute trend errors from below.
minimax_lower_bound = abs(rise_change - fall_change) / 2
assert minimax_lower_bound == F(3, 4)

print('Both worlds have the same joint notification law: independent Poisson counts with means 100 and 80.')
print(f'True incidence changes: {fall_change:+.0%} versus {rise_change:+.0%}.')
print(f'Expected notification MSE: candidate {candidate_loss}, persistence baseline {baseline_loss}, in either world.')
print(f'In at least one world, any notification-only trend estimator has expected absolute error of at least {100 * minimax_lower_bound} percentage points.')
