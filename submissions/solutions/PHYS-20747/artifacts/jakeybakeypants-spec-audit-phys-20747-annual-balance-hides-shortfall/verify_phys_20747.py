def operate(inflows, demands, capacity, initial):
    stock = initial
    deficits = []
    spills = []
    for inflow, demand in zip(inflows, demands):
        available = stock + inflow
        delivered = min(demand, available)
        remainder = available - delivered
        next_stock = min(capacity, remainder)
        spill = remainder - next_stock
        assert stock + inflow == delivered + next_stock + spill
        deficits.append(demand - delivered)
        spills.append(spill)
        stock = next_stock
    return stock, tuple(deficits), tuple(spills)


def main():
    demands = (100, 20)
    capacity = 30
    scenarios = {'aligned': (100, 20), 'shifted': (20, 100)}
    assert sorted(scenarios['aligned']) == sorted(scenarios['shifted'])
    expected = {'aligned': 0, 'shifted': 50}
    for name, inflows in scenarios.items():
        exact_annual_balance = sum(inflows) - sum(demands)
        assert exact_annual_balance == 0
        # Every feasible policy starts with at most capacity in storage.
        # This bounds first-season service even when dispatch is optimized.
        deficit_lower_bound = max(0, demands[0] - inflows[0] - capacity)
        initial = 0 if name == 'aligned' else capacity
        final, deficits, spills = operate(inflows, demands, capacity, initial)
        assert final == initial
        total_deficit = sum(deficits)
        assert total_deficit == deficit_lower_bound == expected[name]
        assert sum(inflows) == sum(demands) - total_deficit + sum(spills)
        print(f'{name}: annual inflow={sum(inflows)}, annual demand={sum(demands)}, exact annual residual={exact_annual_balance}, cyclic storage={initial}->{final}, seasonal deficits={deficits}, spill={sum(spills)}, optimal total deficit={total_deficit}')
    print('Same exact annual balance and same inflow multiset; optimal demand served is 120/120 versus 70/120.')
    print('Specification counterexample, not a test of a deployed verifier.')


if __name__ == '__main__':
    main()
