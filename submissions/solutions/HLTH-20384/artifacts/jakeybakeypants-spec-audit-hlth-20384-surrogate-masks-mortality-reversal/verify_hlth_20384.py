from fractions import Fraction


def evaluate(treated, deaths_under_treatment):
    patients = 1000
    marker_total = 0
    deaths = 0
    for patient in range(patients):
        baseline_marker = 10 + patient % 5
        marker_total += baseline_marker - (4 if treated else 0)
        death_count = deaths_under_treatment if treated else 200
        deaths += patient < death_count
    return Fraction(marker_total, patients), Fraction(deaths, patients)


def main():
    print('Synthetic cohorts. Lower mean oxidative-stress marker wins.')
    observed = {}
    for world, treated_deaths in [('benefit', 100), ('harm', 300)]:
        baseline_marker, baseline_risk = evaluate(False, treated_deaths)
        candidate_marker, candidate_risk = evaluate(True, treated_deaths)
        marker_gain = baseline_marker - candidate_marker
        risk_difference = candidate_risk - baseline_risk
        assert marker_gain > 0
        observed[world] = (baseline_marker, candidate_marker, baseline_risk, risk_difference)
        print(f'{world}: marker {float(baseline_marker):g} -> {float(candidate_marker):g}, '
              f'mortality {float(baseline_risk):.0%} -> {float(candidate_risk):.0%}, '
              f'risk difference {float(100 * risk_difference):+.0f} percentage points')
    assert observed['benefit'][:3] == observed['harm'][:3]
    assert observed['benefit'][3] == Fraction(-1, 10)
    assert observed['harm'][3] == Fraction(1, 10)
    print('Verified: identical benchmark inputs and scores permit opposite mortality effects.')


if __name__ == '__main__':
    main()
