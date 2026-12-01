from fractions import Fraction


CASES = 100
EARLY_WEEK = 12
FOLLOWUP_WEEK = 52


def synthetic_trajectories(early_remissions, sustained_remissions):
    assert 0 <= sustained_remissions <= early_remissions <= CASES
    return tuple(
        tuple(
            patient < early_remissions
            and week >= 4
            and (patient < sustained_remissions or week < 20)
            for week in range(FOLLOWUP_WEEK + 1)
        )
        for patient in range(CASES)
    )


def early_rate(trajectories):
    return Fraction(sum(row[EARLY_WEEK] for row in trajectories), CASES)


def sustained_rate(trajectories):
    return Fraction(
        sum(all(row[EARLY_WEEK:FOLLOWUP_WEEK + 1]) for row in trajectories),
        CASES,
    )


def main():
    baseline = synthetic_trajectories(50, 45)
    transient = synthetic_trajectories(80, 20)
    durable = synthetic_trajectories(80, 75)
    assert all(
        left[:EARLY_WEEK + 1] == right[:EARLY_WEEK + 1]
        for left, right in zip(transient, durable, strict=True)
    )
    early_gain = early_rate(transient) - early_rate(baseline)
    transient_gain = sustained_rate(transient) - sustained_rate(baseline)
    durable_gain = sustained_rate(durable) - sustained_rate(baseline)
    assert early_gain == early_rate(durable) - early_rate(baseline) == Fraction(30, 100)
    assert transient_gain == Fraction(-25, 100)
    assert durable_gain == Fraction(30, 100)
    print('Synthetic cohort: 100 fully observed cases per scenario')
    print('Scenario         Week 12 remission    Sustained weeks 12 to 52')
    for label, trajectories in [('Baseline', baseline), ('Transient', transient), ('Durable', durable)]:
        print(f'{label:12} {float(early_rate(trajectories)):>19.0%} {float(sustained_rate(trajectories)):>25.0%}')
    print('Both candidates have identical patient-level trajectories through week 12.')
    print(f'Both beat baseline at week 12 by {100 * float(early_gain):+.0f} percentage points.')
    print(f'Sustained margins versus baseline: transient {100 * float(transient_gain):+.0f}, durable {100 * float(durable_gain):+.0f} percentage points.')


if __name__ == '__main__':
    main()
