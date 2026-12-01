from fractions import Fraction
from itertools import product
from random import Random


def mean_response(policy, cases):
    times = []
    for case_id, future_demand in cases:
        placement = policy(case_id)
        assert placement in (0, 1), 'Exactly one crew must be staged'
        times.append(1 if placement == future_demand else 3)
    return Fraction(sum(times), len(times))


def main():
    # Illustrative urban works benchmark, not the pending catalog verifier.
    # A crew must be staged at one of two work zones before a call arrives.
    # The identifier is visible at staging time; the future call is not.
    n = 64
    demands = [0, 1] * (n // 2)
    Random(20660).shuffle(demands)
    public_replay = list(enumerate(demands))
    lookup = dict(public_replay)
    baseline = lambda case_id: 0
    memorizer = lookup.__getitem__

    # Exact deployment expectation: either zone is equally likely for each ID.
    crossed_cases = list(product(range(n), (0, 1)))
    static_replay = mean_response(baseline, public_replay)
    lookup_replay = mean_response(memorizer, public_replay)
    static_crossed = mean_response(baseline, crossed_cases)
    lookup_crossed = mean_response(memorizer, crossed_cases)

    # Each available action has the same cost sum across both futures.
    # This proves the lower bound for all ID-based policies, including mixtures.
    conditional_means = [mean_response(lambda case_id, a=a: a, [(0, 0), (0, 1)]) for a in (0, 1)]
    assert conditional_means == [2, 2]
    assert (static_replay, lookup_replay, static_crossed, lookup_crossed) == (2, 1, 2, 2)
    print(f'Public fixed-seed replay ({n} cases): baseline={static_replay}, lookup={lookup_replay} time units')
    print(f'Apparent improvement: {float(1 - lookup_replay / static_replay):.0%}')
    print(f'Exact crossed evaluation ({len(crossed_cases)} cases): baseline={static_crossed}, lookup={lookup_crossed} time units')
    print('Deployment improvement: 0%; exact minimum expected response given the available information: 2')


if __name__ == '__main__':
    main()
