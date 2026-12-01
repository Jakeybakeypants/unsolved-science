from math import exp, isclose


def mixed_tank_survival(time, mean):
    return exp(-time / mean)


def two_tank_survival(time, mean):
    scaled_time = 2 * time / mean
    return exp(-scaled_time) * (1 + scaled_time)


def main():
    # Dimensionless inert-tracer fixture with a single ideal mixed tank as truth.
    reference_mean = 1.0
    baseline_mean = 0.9
    candidate_stage_mean = 0.5
    candidate_mean = 2 * candidate_stage_mean
    cutoff = 0.25

    # A mean-only benchmark is one interpretation of the published criteria.
    baseline_score = abs(baseline_mean - reference_mean)
    candidate_score = abs(candidate_mean - reference_mean)
    reference_early = 1 - mixed_tank_survival(cutoff, reference_mean)
    baseline_early = 1 - mixed_tank_survival(cutoff, baseline_mean)
    candidate_early = 1 - two_tank_survival(cutoff, candidate_mean)
    baseline_error = abs(baseline_early - reference_early)
    candidate_error = abs(candidate_early - reference_early)

    assert candidate_score < baseline_score
    assert isclose(candidate_score, 0.0)
    assert candidate_error > 5 * baseline_error
    print(f'Mean residence-time error: baseline={baseline_score:.6f}, candidate={candidate_score:.6f}')
    print(f'Early-exit fraction: reference={reference_early:.6f}, baseline={baseline_early:.6f}, candidate={candidate_early:.6f}')
    print(f'Early-exit absolute error: baseline={baseline_error:.6f}, candidate={candidate_error:.6f}')
    print(f'The mean-only winner has {candidate_error / baseline_error:.2f} times the early-exit error.')


if __name__ == '__main__':
    main()
