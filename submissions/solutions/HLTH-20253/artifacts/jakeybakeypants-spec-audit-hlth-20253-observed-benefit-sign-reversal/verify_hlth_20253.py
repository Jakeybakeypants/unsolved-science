from fractions import Fraction


def observed_table(patients):
    return tuple(
        sum(assigned == arm and (y1 if assigned else y0) == outcome
            for assigned, y0, y1 in patients)
        for arm in (0, 1) for outcome in (0, 1)
    )


def average_treatment_effect(patients):
    return Fraction(sum(y1 - y0 for _, y0, y1 in patients), len(patients))


def main():
    # Synthetic fixed-time binary recovery outcomes. Each row stores assignment,
    # recovery under control, and recovery under treatment.
    observed_rows = [(0, 0)] * 30 + [(0, 1)] * 20 + [(1, 0)] * 10 + [(1, 1)] * 40
    harm_world = [(arm, outcome, 0) if arm == 0 else (arm, 1, outcome)
                  for arm, outcome in observed_rows]
    benefit_world = [(arm, outcome, 1) if arm == 0 else (arm, 0, outcome)
                     for arm, outcome in observed_rows]
    table = observed_table(harm_world)
    assert table == observed_table(benefit_world) == (30, 20, 10, 40)
    control_failures, control_recoveries, treated_failures, treated_recoveries = table
    observed_difference = (
        Fraction(treated_recoveries, treated_failures + treated_recoveries)
        - Fraction(control_recoveries, control_failures + control_recoveries)
    )
    lower = average_treatment_effect(harm_world)
    upper = average_treatment_effect(benefit_world)
    assert observed_difference == Fraction(2, 5)
    assert lower == Fraction(-3, 10) and upper == Fraction(7, 10)
    print('Identical observed recoveries in both worlds: control 20/50, treatment 40/50')
    print(f'Reproducible observed recovery difference: {100 * float(observed_difference):+.0f} percentage points')
    print(f'True average treatment effect in world A: {100 * float(lower):+.0f} percentage points')
    print(f'True average treatment effect in world B: {100 * float(upper):+.0f} percentage points')
    print(f'Width of the sharp identification interval: {100 * float(upper - lower):.0f} percentage points')


if __name__ == '__main__':
    main()
