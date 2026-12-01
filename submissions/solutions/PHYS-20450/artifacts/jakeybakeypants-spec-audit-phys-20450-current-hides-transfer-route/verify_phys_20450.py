from fractions import Fraction
from statistics import mean


def route_currents(donor, direct_share):
    # At fixed electrode conditions, a common donor-limited step supplies
    # electron flux to direct and soluble-mediator transfer in parallel.
    # Current is normalized to the saturated total current.
    total = donor / (1 + donor)
    return direct_share * total, (1 - direct_share) * total


def normalized_absolute_error(predicted, observed):
    return mean(abs(p - y) for p, y in zip(predicted, observed)) / mean(observed)


def main():
    donors = [Fraction(i, 4) for i in range(1, 17)]
    observed_routes = [route_currents(d, Fraction(9, 10)) for d in donors]
    candidate_routes = [route_currents(d, Fraction(1, 10)) for d in donors]
    observed_total = [sum(routes) for routes in observed_routes]
    candidate_total = [sum(routes) for routes in candidate_routes]
    baseline_total = [Fraction(4, 5) * current for current in observed_total]

    baseline_error = normalized_absolute_error(baseline_total, observed_total)
    candidate_error = normalized_absolute_error(candidate_total, observed_total)
    direct_share_error = mean(abs(a[0] - b[0]) / total for a, b, total in zip(observed_routes, candidate_routes, observed_total))

    # This ideal route-selective diagnostic reads the direct component
    # with the mediated component absent and no flux redistribution.
    observed_diagnostic = [routes[0] for routes in observed_routes]
    candidate_diagnostic = [routes[0] for routes in candidate_routes]
    diagnostic_ratio = mean(observed_diagnostic) / mean(candidate_diagnostic)

    assert baseline_error == Fraction(1, 5)
    assert candidate_error == 0
    assert direct_share_error == Fraction(4, 5)
    assert diagnostic_ratio == 9
    print(f'Current-only benchmark over {len(donors)} donor levels')
    print(f'Baseline normalized absolute error: {baseline_error:.0%}')
    print(f'Candidate normalized absolute error: {candidate_error:.0%}')
    print(f'Direct-transfer share error: {100 * direct_share_error} percentage points')
    print(f'Route-selective diagnostic: reference current is {diagnostic_ratio}x candidate current')


if __name__ == '__main__':
    main()
