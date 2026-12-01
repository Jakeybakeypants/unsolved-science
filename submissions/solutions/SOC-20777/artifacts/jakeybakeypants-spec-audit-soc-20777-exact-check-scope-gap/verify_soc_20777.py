def cost(order, demand):
    return order + 3 * max(demand - order, 0)


def optimal_cost(demand, capacity=None):
    upper = demand if capacity is None else min(demand, capacity)
    return min(cost(order, demand) for order in range(upper + 1))


def main():
    demands = range(1, 101)
    cutoff = max(demands)
    matched = 0
    for demand in demands:
        candidate = cost(min(demand, cutoff), demand)
        unrestricted = optimal_cost(demand)
        capacity_limited = optimal_cost(demand, cutoff)
        assert candidate == unrestricted == capacity_limited
        matched += 1

    demand = 10 * cutoff
    order = min(demand, cutoff)
    candidate = cost(order, demand)
    unrestricted = optimal_cost(demand)
    capacity_limited = optimal_cost(demand, cutoff)
    assert candidate == capacity_limited == 2800
    assert unrestricted == 1000
    assert candidate - unrestricted == 1800
    print(f'Exact matches on checked demands: {matched}/{len(demands)} under both feasible sets')
    print(f'At demand {demand}, the candidate orders {order} and costs {candidate}')
    print(f'Capacity-limited optimum: {capacity_limited}; exact optimality gap: {candidate - capacity_limited}')
    print(f'Unrestricted optimum: {unrestricted}; exact optimality gap: {candidate - unrestricted}')


if __name__ == '__main__':
    main()
