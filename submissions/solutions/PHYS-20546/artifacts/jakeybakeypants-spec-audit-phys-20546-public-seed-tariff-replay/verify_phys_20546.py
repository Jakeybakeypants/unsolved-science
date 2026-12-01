from random import Random
from statistics import mean


def workload(seed, size=256):
    rng = Random(seed)
    return [(case_id, (1, 10) if rng.randrange(2) == 0 else (10, 1))
            for case_id in range(size)]


def tariff_aware(case_id, prices):
    return (1, 0) if prices[0] < prices[1] else (0, 1)


def baseline(case_id, prices):
    return (0.5, 0.5)


def checked_mean_cost(policy, cases):
    costs = []
    for case_id, prices in cases:
        q0, q1 = policy(case_id, prices)
        assert 0 <= q0 <= 1 and 0 <= q1 <= 1 and q0 + q1 == 1
        costs.append(q0 * prices[0] + q1 * prices[1])
    return mean(costs)


def main():
    public = workload(20546)
    table = {case_id: tariff_aware(case_id, prices) for case_id, prices in public}

    def replay(case_id, prices):
        return table[case_id]

    fresh = workload(20547)
    swapped = [(case_id, prices[::-1]) for case_id, prices in public]
    print('Specification witness only: no pending verifier was run.')
    results = {}
    for label, cases in [('public fixed seed', public), ('fresh seed', fresh), ('paired tariff swap', swapped)]:
        b, r, a = [checked_mean_cost(policy, cases) for policy in (baseline, replay, tariff_aware)]
        results[label] = (b, r, a)
        print(f'{label}: mean cost baseline={b:.4f}, replay={r:.4f}, tariff-aware={a:.4f}; replay improvement={100 * (b - r) / b:+.2f}%')
    assert results['public fixed seed'] == (5.5, 1, 1)
    assert checked_mean_cost(replay, workload(20546)) == 1
    assert results['fresh seed'][1] > results['fresh seed'][2]
    assert results['paired tariff swap'] == (5.5, 10, 1)
    print('Replay ties the feasible optimum on every public case without reading its tariff, then pays 10 times the optimum on every paired swap.')


if __name__ == '__main__':
    main()
