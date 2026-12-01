from fractions import Fraction


def risk_difference(treated_events, treated_total, control_events, control_total):
    return Fraction(treated_events, treated_total) - Fraction(control_events, control_total)


def main():
    assigned_per_arm = 100
    observed_per_arm = 80
    treated_events = 8
    control_events = 16
    missing_per_arm = assigned_per_arm - observed_per_arm

    observed = risk_difference(treated_events, observed_per_arm, control_events, observed_per_arm)
    lower = risk_difference(treated_events, assigned_per_arm, control_events + missing_per_arm, assigned_per_arm)
    upper = risk_difference(treated_events + missing_per_arm, assigned_per_arm, control_events, assigned_per_arm)

    assert observed == Fraction(-10, 100)
    assert lower == Fraction(-28, 100)
    assert upper == Fraction(12, 100)
    assert lower < 0 < upper

    print('Synthetic example: 100 animals assigned per arm, with 80 assessed per arm.')
    print('Observed recurrence: treatment 8/80, control 16/80.')
    print(f'Complete-case risk difference: {100 * float(observed):+.1f} percentage points.')
    print(f'Sharp bounds across every binary completion: [{100 * float(lower):+.1f}, {100 * float(upper):+.1f}] percentage points.')
    print('Sign-reversing completion: treatment 28/100, control 16/100.')
    print('Both arms have 80% follow-up, but the observed data cannot determine the direction of the full-cohort difference.')


if __name__ == '__main__':
    main()
