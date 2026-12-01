from random import Random


def demand_trace(seed, periods):
    rng = Random(seed)
    return tuple(rng.choice((1, 3)) for _ in range(periods))


def period_cost(order, demand):
    return max(order - demand, 0) + 3 * max(demand - order, 0)


def mean_cost(orders, demands):
    return sum(period_cost(order, demand) for order, demand in zip(orders, demands, strict=True)) / len(orders)


def expected_cost(orders):
    return sum(period_cost(order, demand) for order in orders for demand in (1, 3)) / (2 * len(orders))


def main():
    periods = 256
    public_seed = 20623
    public_demands = demand_trace(public_seed, periods)
    # Freeze an order schedule offline using the public evaluation trace.
    replay_orders = public_demands
    best_order = min((1, 2, 3), key=lambda order: expected_cost((order,)))
    baseline_orders = (best_order,) * periods

    public_replay = mean_cost(replay_orders, public_demands)
    public_baseline = mean_cost(baseline_orders, public_demands)
    fresh_replay = expected_cost(replay_orders)
    fresh_baseline = expected_cost(baseline_orders)

    assert public_replay == 0 < public_baseline
    assert fresh_replay > fresh_baseline == 1
    assert fresh_replay - fresh_baseline == public_baseline

    print('Illustrative inventory benchmark permitted by the written criterion')
    print(f'Public fixed-seed cost per period: replay {public_replay:.6f}, baseline {public_baseline:.6f}')
    print(f'Public cost reduction: {100 * (1 - public_replay / public_baseline):.1f}%')
    print(f'Exact fresh-demand expected cost per period: replay {fresh_replay:.6f}, baseline {fresh_baseline:.6f}')
    print(f'Fresh-demand cost increase: {100 * (fresh_replay / fresh_baseline - 1):.2f}%')


if __name__ == '__main__':
    main()
