def observed_view(outcomes, followed):
    return tuple((i, y if i < followed else None) for i, y in enumerate(outcomes))


def main():
    # Synthetic cohort of 1,000 hospital survivors, all eligible for day-90 assessment.
    observed = (1,) * 120 + (0,) * 480
    n = 1000
    missing = n - len(observed)
    worlds = {
        'A': observed + (1,) * 40 + (0,) * 360,
        'B': observed + (1,) * 320 + (0,) * 80,
    }
    assert all(len(outcomes) == n for outcomes in worlds.values())
    views = [observed_view(outcomes, len(observed)) for outcomes in worlds.values()]
    assert views[0] == views[1]
    recorded = [y for _, y in views[0] if y is not None]
    positives = sum(recorded)
    lower, upper = positives / n, (positives + missing) / n
    # Extremal completions attain both bounds without changing the observed rows.
    for fill, bound in ((0, lower), (1, upper)):
        completion = observed + (fill,) * missing
        assert observed_view(completion, len(observed)) == views[0]
        assert sum(completion) / n == bound
    threshold = 0.25
    rates = {name: sum(outcomes) / n for name, outcomes in worlds.items()}
    assert rates['A'] < threshold < rates['B']
    print(f'Observed rows identical: {positives}/{len(recorded)} assessed survivors impaired ({positives / len(recorded):.1%}); {missing}/{n} unassessed.')
    for name, rate in rates.items():
        print(f'World {name}: true full-cohort prevalence {rate:.1%}; below illustrative 25% threshold: {rate < threshold}.')
    print(f'Sharp full-cohort prevalence bounds without missing-outcome assumptions: [{lower:.1%}, {upper:.1%}].')


if __name__ == '__main__':
    main()
