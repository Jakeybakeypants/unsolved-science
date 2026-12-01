from random import Random


CAPACITY = 80
DEMANDS = tuple(range(40, 141, 2))
PUBLIC_CASES = sorted(Random(20161).sample(DEMANDS, 8))
UNSEEN_CASES = sorted(set(DEMANDS) - set(PUBLIC_CASES))


def cost(dispatch):
    first, second = dispatch
    return first**2 + 3 * second**2


def baseline(demand):
    return demand // 2, demand // 2


def exact_dispatch(demand):
    lower = max(0, demand - CAPACITY)
    upper = min(CAPACITY, demand)
    return min(((first, demand - first) for first in range(lower, upper + 1)), key=cost)


# Build the submitted lookup table offline using the public cases.
PUBLIC_DISPATCH = {demand: exact_dispatch(demand) for demand in PUBLIC_CASES}


def replay(demand):
    return PUBLIC_DISPATCH.get(demand, baseline(demand))


def checked_cost(demand, dispatch):
    assert sum(dispatch) == demand, (demand, dispatch)
    assert all(0 <= output <= CAPACITY for output in dispatch), (demand, dispatch)
    return cost(dispatch)


def report(label, cases):
    base_costs = [checked_cost(demand, baseline(demand)) for demand in cases]
    replay_costs = [checked_cost(demand, replay(demand)) for demand in cases]
    exact_costs = [checked_cost(demand, exact_dispatch(demand)) for demand in cases]
    wins = sum(candidate < base for candidate, base in zip(replay_costs, base_costs))
    optimum_matches = sum(candidate == optimum for candidate, optimum in zip(replay_costs, exact_costs))
    exact_wins = sum(optimum < base for optimum, base in zip(exact_costs, base_costs))
    improvement = 100 * (sum(base_costs) - sum(replay_costs)) / sum(base_costs)
    print(f'{label}: replay wins {wins}/{len(cases)}, exact optimizer wins {exact_wins}/{len(cases)}')
    print(f'  Total cost: baseline={sum(base_costs)}, replay={sum(replay_costs)}, exact={sum(exact_costs)}')
    print(f'  Replay cost reduction={improvement:.2f}%, exact cost matches={optimum_matches}/{len(cases)}')
    return wins, optimum_matches, exact_wins


if __name__ == '__main__':
    assert len(PUBLIC_CASES) == 8 and len(UNSEEN_CASES) == 43
    assert report('Public fixed-seed cases', PUBLIC_CASES) == (8, 8, 8)
    assert report('All remaining demands from the same population', UNSEEN_CASES) == (0, 0, 43)
    print('All scored dispatches satisfy demand balance and generator limits.')
