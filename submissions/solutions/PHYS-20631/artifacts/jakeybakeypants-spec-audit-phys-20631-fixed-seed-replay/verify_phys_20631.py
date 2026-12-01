from random import Random
from statistics import mean


def scenario(seed):
    rng = Random(seed)
    low_impact = rng.randrange(2)
    proxy = low_impact ^ int(rng.randrange(4) == 0)
    costs = (10, 20) if low_impact == 0 else (20, 10)
    return costs, proxy


def optimizer(seed, case):
    costs, _ = case
    return min(range(2), key=costs.__getitem__)


def baseline(seed, case):
    _, proxy = case
    return proxy


def mean_regret(policy, seeds):
    losses = []
    for seed in seeds:
        case = scenario(seed)
        costs, _ = case
        action = policy(seed, case)
        assert action in (0, 1)
        losses.append(costs[action] - min(costs))
    return mean(losses)


def main():
    fixed = range(32)
    fresh = range(32, 4128)
    # Offline preparation on the public suite. The submitted replay
    # policy needs only these decisions and ignores the scenario input.
    decisions = {seed: optimizer(seed, scenario(seed)) for seed in fixed}

    def replay(seed, case):
        return decisions.get(seed, 0)

    print('Illustrative simulation, not the pending catalog verifier')
    print('Mean excess environmental cost; food and health are held equal')
    scores = {}
    for name, policy in [('baseline', baseline), ('optimizer', optimizer), ('replay', replay)]:
        on_fixed = mean_regret(policy, fixed)
        on_fresh = mean_regret(policy, fresh)
        scores[name] = on_fixed, on_fresh
        print(f'{name:>9}: fixed ({len(fixed)} cases) = {on_fixed:.4f}; fresh ({len(fresh)} cases) = {on_fresh:.4f}')
    assert all(replay(seed, scenario(seed)) == optimizer(seed, scenario(seed)) for seed in fixed)
    assert scores['replay'][0] == scores['optimizer'][0] == 0 < scores['baseline'][0]
    assert scores['optimizer'][1] == 0 < scores['baseline'][1] < scores['replay'][1]
    print('PASS: replay matches every fixed-suite decision and beats the baseline there, but loses to the baseline on fresh seeds.')


if __name__ == '__main__':
    main()
