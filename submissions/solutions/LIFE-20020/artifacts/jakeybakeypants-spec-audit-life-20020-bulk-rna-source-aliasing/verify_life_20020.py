from math import lgamma, log

# Rows are measured RNA features; columns are known source profiles.
# Equal column totals make source fractions comparable at fixed exposure.
profiles = ((6, 2, 4), (3, 3, 3), (1, 5, 3))
mixtures = ((45, 45, 10), (5, 5, 90))


def expected_counts(profile_rows, mixture):
    return tuple(sum(a * b for a, b in zip(row, mixture)) for row in profile_rows)


def poisson_log_likelihood(observed, rates):
    return sum(k * log(rate) - rate - lgamma(k + 1) for k, rate in zip(observed, rates))


assert tuple(sum(col) for col in zip(*profiles)) == (10, 10, 10)
assert all(sum(mixture) == 100 for mixture in mixtures)
assert all(2 * c == a + b for a, b, c in profiles)
assert len(set(zip(*profiles))) == 3
rates_a, rates_b = (expected_counts(profiles, mixture) for mixture in mixtures)
assert rates_a == rates_b == (400, 300, 300)

# Fixed illustrative replicate counts, not experimental observations.
replicates = ((412, 287, 301), (387, 319, 294), (406, 302, 292))
ll_a = sum(poisson_log_likelihood(y, rates_a) for y in replicates)
ll_b = sum(poisson_log_likelihood(y, rates_b) for y in replicates)
assert ll_a == ll_b

gap_points = abs(mixtures[1][2] - mixtures[0][2])
assert gap_points == 80

# An illustrative independent observable makes the columns full rank.
augmented = profiles + ((0, 0, 10),)
marker_a, marker_b = (expected_counts(augmented, m)[-1] for m in mixtures)
minor_det = 10 * (profiles[0][0] * profiles[1][1] - profiles[0][1] * profiles[1][0])
assert minor_det == 120 and (marker_a, marker_b) == (100, 900)

print(f'Expected bulk counts: {rates_a} versus {rates_b}')
print(f'Illustrative replicate log likelihoods: {ll_a:.6f} versus {ll_b:.6f}')
print('Equal rates imply identical joint count laws for any number of independent same-panel replicates.')
print(f'Source C gap: {gap_points} percentage points; worst-case expected absolute error is at least {gap_points / 2:g} points.')
print(f'Independent observable: expected counts {marker_a} versus {marker_b}; augmented matrix minor determinant {minor_det}.')
