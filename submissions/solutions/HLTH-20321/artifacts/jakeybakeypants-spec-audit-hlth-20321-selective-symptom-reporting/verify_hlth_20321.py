def observed_rate(outcomes):
    observed = [value for value in outcomes if value is not None]
    return sum(observed) / len(observed)


def apply_mask(outcomes, mask):
    return [value if keep else None for value, keep in zip(outcomes, mask, strict=True)]


def main():
    # Paired synthetic cohort: 1 denotes clinically meaningful symptom relief.
    # All 100 people are alive at the same follow-up time in every scenario.
    baseline = [1] * 60 + [0] * 40
    mask = [True] * 45 + [False] * 50 + [True] * 5
    reported = apply_mask(baseline, mask)
    lower = [0 if value is None else value for value in reported]
    upper = [1 if value is None else value for value in reported]
    assert all(apply_mask(world, mask) == reported for world in (lower, baseline, upper))
    cohort_size = len(baseline)
    n_reported = sum(mask)
    baseline_rate = sum(baseline) / cohort_size
    claimed_rate = observed_rate(reported)
    lower_rate = sum(lower) / cohort_size
    upper_rate = sum(upper) / cohort_size
    assert (sum(lower), sum(baseline), sum(upper), n_reported) == (45, 60, 95, 50)
    assert lower_rate < baseline_rate < claimed_rate < upper_rate
    losses = sum(b > c for b, c in zip(baseline, lower, strict=True))
    gains = sum(b < c for b, c in zip(baseline, lower, strict=True))
    assert (losses, gains) == (15, 0)
    print(f'Baseline full-cohort relief: {sum(baseline)}/{cohort_size} = {baseline_rate:.0%}')
    print(f'Candidate complete-case relief: {sum(lower)}/{n_reported} = {claimed_rate:.0%}')
    print(f'Apparent gain from reporting alone: {100 * (claimed_rate - baseline_rate):+.0f} percentage points')
    print(f'Same reports, sharp full-cohort relief bounds: {lower_rate:.0%} to {upper_rate:.0%}')
    print(f'Same reports, true gain ranges from {100 * (lower_rate - baseline_rate):+.0f} to {100 * (upper_rate - baseline_rate):+.0f} percentage points, including zero')
    print(f'In the worse completion, {losses} lose relief and {gains} gain relief')


if __name__ == '__main__':
    main()
