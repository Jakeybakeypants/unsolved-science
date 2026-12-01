from fractions import Fraction


def build_panel(treated_without_policy):
    # Each row records group, two pre-policy outcomes, and both post-policy potential outcomes.
    return [
        (group, int(person < 5), int(person < 10),
         int(person < (treated_without_policy if group else 20)),
         int(person < 30) if group else int(person < 20))
        for group in (0, 1)
        for person in range(100)
    ]


def observe(panel):
    return [
        (group, early, late, with_policy if group else without_policy)
        for group, early, late, without_policy, with_policy in panel
    ]


def rates(observations, group):
    outcomes = [row[1:] for row in observations if row[0] == group]
    return tuple(Fraction(sum(period), len(outcomes)) for period in zip(*outcomes))


def treated_effect(panel):
    effects = [row[4] - row[3] for row in panel if row[0] == 1]
    return Fraction(sum(effects), len(effects))


def main():
    positive_world = build_panel(20)
    negative_world = build_panel(40)
    observations = observe(positive_world)
    assert observations == observe(negative_world)
    control = rates(observations, 0)
    treated = rates(observations, 1)
    assert control == (Fraction(1, 20), Fraction(1, 10), Fraction(1, 5))
    assert treated == (Fraction(1, 20), Fraction(1, 10), Fraction(3, 10))
    pre_did = (treated[1] - treated[0]) - (control[1] - control[0])
    post_did = (treated[2] - treated[1]) - (control[2] - control[1])
    effects = (treated_effect(positive_world), treated_effect(negative_world))
    assert pre_did == 0
    assert post_did == Fraction(1, 10)
    assert effects == (Fraction(1, 10), Fraction(-1, 10))
    print(f'Identical observed individual records in both worlds: {len(observations)}')
    print('Observed control rates: 5%, 10%, 20%')
    print('Observed treated rates: 5%, 10%, 30%')
    print(f'Pre-policy difference in differences: {pre_did * 100} percentage points')
    print(f'Post-policy difference in differences in both worlds: {post_did * 100:+} percentage points' if False else f'Post-policy difference in differences in both worlds: +{post_did * 100} percentage points')
    print('Treated post-policy rate without policy: 20% in world A and 40% in world B')
    print(f'True effects on treated units: +{effects[0] * 100} and {effects[1] * 100} percentage points')


if __name__ == '__main__':
    main()
