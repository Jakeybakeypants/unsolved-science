from fractions import Fraction
from itertools import product


def probability_table(states):
    return {
        state: Fraction(states.count(state), len(states))
        for state in product((0, 1), repeat=2)
    }


def outage_marginals(table):
    return tuple(
        sum(p for state, p in table.items() if state[service] == 1)
        for service in range(2)
    )


def main():
    # A 1 means the service is down. The system needs either service online.
    reference = probability_table([(0, 0), (1, 1)])
    candidate = probability_table([(0, 1), (1, 0)])
    reference_marginals = outage_marginals(reference)
    candidate_marginals = outage_marginals(candidate)
    marginal_error = max(abs(a - b) for a, b in zip(reference_marginals, candidate_marginals))
    reference_risk = reference[(1, 1)]
    candidate_risk = candidate[(1, 1)]
    total_variation = sum(abs(reference[state] - candidate[state]) for state in reference) / 2

    assert reference_marginals == candidate_marginals == (Fraction(1, 2), Fraction(1, 2))
    assert marginal_error == 0
    assert reference_risk - candidate_risk == Fraction(1, 2)
    assert total_variation == 1

    print(f'Maximum per-service outage probability error: {marginal_error}')
    print(f'System outage probability: reference={reference_risk}, candidate={candidate_risk}')
    print(f'Absolute system outage probability error: {abs(reference_risk - candidate_risk)}')
    print(f'Joint total variation distance: {total_variation}')


if __name__ == '__main__':
    main()
