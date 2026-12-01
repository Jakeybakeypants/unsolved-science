from fractions import Fraction


def disclosed_evidence(baseline, followup, registered):
    return baseline, registered, tuple((index, followup[index]) for index in registered)


def percent_change(before, after):
    return 100 * (after - before) / before


def main():
    # Each mine produces one kilogram of gold per period.
    # Values are kilograms of mercury released per mine per period.
    registered = tuple(range(20))
    baseline = (Fraction(1, 10),) * 20 + (Fraction(1),) * 80
    improving = (Fraction(1, 20),) * 20 + (Fraction(1, 2),) * 80
    worsening = (Fraction(1, 20),) * 20 + (Fraction(5, 4),) * 80

    evidence = disclosed_evidence(baseline, improving, registered)
    assert evidence == disclosed_evidence(baseline, worsening, registered)
    disclosed_baseline, disclosed_registry, followup_measurements = evidence
    panel_before = sum(disclosed_baseline[index] for index in disclosed_registry)
    panel_after = sum(release for _, release in followup_measurements)
    panel_change = percent_change(panel_before, panel_after)
    region_before = sum(baseline)
    improving_after = sum(improving)
    worsening_after = sum(worsening)

    assert panel_change == -50
    assert (region_before, improving_after, worsening_after) == (82, 41, 101)
    assert improving_after < region_before < worsening_after

    print(f'Identical disclosed evidence in both scenarios: {len(baseline)} baseline measurements and {len(followup_measurements)} registered follow-up measurements')
    print(f'Registered panel: {panel_before} to {panel_after} kg mercury released ({float(panel_change):+.2f}%)')
    for label, region_after in [('Improving', improving_after), ('Worsening', worsening_after)]:
        change = percent_change(region_before, region_after)
        print(f'{label} region: {region_before} to {region_after} kg mercury released ({float(change):+.2f}%)')
    print('The direction of regional change is unidentified even with exact repeat measurements of every registered mine.')


if __name__ == '__main__':
    main()
