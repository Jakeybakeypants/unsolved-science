from fractions import Fraction


def brier(events, total, probability):
    return (events * (1 - probability) ** 2 + (total - events) * probability ** 2) / total


def main():
    # Synthetic counts. Each tuple is ordered as comparator, CO2.
    # Both endpoints are adverse, so a negative risk difference favors CO2.
    arm_size = 991
    endpoints = {'pain': (396, 198), 'inadequate visualization': (198, 396)}
    results = []
    print(f'Synthetic procedures: {2 * arm_size}')
    for endpoint, counts in endpoints.items():
        pooled_risk = Fraction(sum(counts), 2 * arm_size)
        arm_risks = tuple(Fraction(count, arm_size) for count in counts)
        baseline = sum(brier(count, arm_size, pooled_risk) for count in counts) / 2
        candidate = sum(brier(count, arm_size, risk) for count, risk in zip(counts, arm_risks)) / 2
        gain = baseline - candidate
        risk_difference = arm_risks[1] - arm_risks[0]
        assert gain == risk_difference ** 2 / 4 and gain > 0
        results.append((baseline, candidate, risk_difference))
        print(f'{endpoint}: baseline Brier={float(baseline):.6f}, candidate Brier={float(candidate):.6f}, gain={float(gain):.6f}, CO2 minus comparator risk={float(risk_difference):+.2%}')
    first, second = results
    assert first[:2] == second[:2]
    assert first[2] == -second[2]
    print('Exact equality of baseline and candidate scores across endpoints, with opposite treatment effects.')


if __name__ == '__main__':
    main()
