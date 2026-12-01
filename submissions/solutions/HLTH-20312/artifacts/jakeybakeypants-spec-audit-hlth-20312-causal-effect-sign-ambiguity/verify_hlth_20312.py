def make_world(treated_without, untreated_with):
    # Each row contains treatment received and both potential outcomes.
    return [
        (1, int(i < treated_without), int(i < 60)) for i in range(100)
    ] + [
        (0, int(i < 40), int(i < untreated_with)) for i in range(100)
    ]


def observed_rows(world):
    return [(a, y1 if a else y0) for a, y0, y1 in world]


def causal_effect(world):
    return sum(y1 - y0 for _, y0, y1 in world) / len(world)


def main():
    benefit = make_world(treated_without=20, untreated_with=80)
    harm = make_world(treated_without=90, untreated_with=10)
    observed = observed_rows(benefit)
    assert observed == observed_rows(harm)
    risks = {}
    for arm in (0, 1):
        outcomes = [y for a, y in observed if a == arm]
        risks[arm] = sum(outcomes) / len(outcomes)
    observed_gap = risks[1] - risks[0]
    benefit_effect = causal_effect(benefit)
    harm_effect = causal_effect(harm)
    assert round(100 * observed_gap) == 20
    assert round(100 * benefit_effect) == 40
    assert round(100 * harm_effect) == -30
    print(f'All {len(observed)} observed treatment and outcome rows match exactly.')
    print(f'Observed favorable outcome rates: {risks[1]:.0%} treated, {risks[0]:.0%} untreated.')
    print(f'Observed difference: {100 * observed_gap:+.0f} percentage points in both worlds.')
    print(f'True causal effects: {100 * benefit_effect:+.0f} versus {100 * harm_effect:+.0f} percentage points.')
    print(f'Causal effects differ by {100 * (benefit_effect - harm_effect):.0f} percentage points.')


if __name__ == '__main__':
    main()
