from math import sqrt

# Synthetic randomized trials with 100 participants per arm and complete follow-up.
# Arm order is control, heuristics only, mindfulness only, both.
# Each count records participants with a favorable binary outcome.
ARM_SIZE = 100
TRIALS = {
    'benefit': (20, 50, 50, 80),
    'harm': (80, 50, 50, 20),
}


def summarize(counts):
    outcomes = tuple(outcome for count in counts
                     for outcome in ([1] * count + [0] * (ARM_SIZE - count)))
    pooled = (len(outcomes), outcomes.count(1), outcomes.count(0))
    control = counts[0] / ARM_SIZE
    combined = counts[3] / ARM_SIZE
    difference = combined - control
    standard_error = sqrt((combined * (1 - combined) + control * (1 - control)) / ARM_SIZE)
    interval = (difference - 1.96 * standard_error, difference + 1.96 * standard_error)
    return pooled, difference, interval


if __name__ == '__main__':
    results = {name: summarize(counts) for name, counts in TRIALS.items()}
    benefit_pooled, benefit_effect, benefit_interval = results['benefit']
    harm_pooled, harm_effect, harm_interval = results['harm']
    assert benefit_pooled == harm_pooled == (400, 200, 200)
    assert benefit_interval[0] > 0 > harm_interval[1]
    print('Both trials have the same pooled endpoint distribution: 200 favorable and 200 unfavorable outcomes.')
    for name, (pooled, effect, interval) in results.items():
        total, favorable, _ = pooled
        lo, hi = interval
        print(f'{name}: pooled favorable rate {favorable / total:.1%}; combined minus control '
              f'{100 * effect:+.1f} percentage points (approximate 95% CI {100 * lo:+.1f} to {100 * hi:+.1f})')
    print(f'Hidden difference between treatment effects: {100 * (benefit_effect - harm_effect):.1f} percentage points.')
