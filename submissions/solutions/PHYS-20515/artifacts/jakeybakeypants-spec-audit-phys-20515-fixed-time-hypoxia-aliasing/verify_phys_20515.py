from math import acos, pi, sin, sqrt

THRESHOLD = 2.0  # mg/L dissolved oxygen
DAYS = 30


def oxygen(hour, mean, amplitude):
    return mean + amplitude * sin(2 * pi * (hour % 24) / 24)


def rmse(model, truth, hours):
    return sqrt(sum((oxygen(h, *model) - oxygen(h, *truth)) ** 2
                    for h in hours) / len(hours))


def hypoxia_hours(model):
    mean, amplitude = model
    z = (mean - THRESHOLD) / amplitude
    return 24 * acos(max(-1.0, min(1.0, z))) / pi


def main():
    # Illustrative benchmark permitted by the written criteria, not a deployed verifier.
    truth = (5.0, 4.0)
    baseline = (5.25, 4.0)
    low_amplitude = (5.0, 1.0)
    fixed_clock = [24 * day for day in range(DAYS)]
    all_hours = list(range(24 * DAYS))
    actual = hypoxia_hours(truth)
    base_score = rmse(baseline, truth, fixed_clock)
    candidate_score = rmse(low_amplitude, truth, fixed_clock)
    base_error = abs(hypoxia_hours(baseline) - actual)
    candidate_error = abs(hypoxia_hours(low_amplitude) - actual)
    assert candidate_score == 0.0 and base_score == 0.25
    assert low_amplitude[0] == truth[0]  # Exact daily means of the sinusoids.
    assert actual > 5.5 and hypoxia_hours(low_amplitude) == 0.0
    assert candidate_error > 5 * base_error > 0
    print(f'True hypoxia: {actual:.3f} h/day below {THRESHOLD:g} mg/L')
    for label, model in [('Illustrative baseline', baseline), ('Low-amplitude candidate', low_amplitude)]:
        print(f'{label}: fixed-clock RMSE={rmse(model, truth, fixed_clock):.3f} mg/L; '
              f'full-cycle hourly RMSE={rmse(model, truth, all_hours):.3f} mg/L; '
              f'hypoxia={hypoxia_hours(model):.3f} h/day; '
              f'hypoxia error={abs(hypoxia_hours(model) - actual):.3f} h/day')
    print('The fixed-clock score ranks the candidate first even though it misses 100% of hypoxic exposure.')


if __name__ == '__main__':
    main()
