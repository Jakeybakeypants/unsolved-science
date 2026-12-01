from fractions import Fraction


def main():
    issues = frozenset(range(100))
    plans = {
        'A': issues - frozenset(range(10)),
        'B': issues - frozenset(range(10, 20)),
    }
    critical_by_instance = {
        '1': frozenset(range(10)),
        '2': frozenset(range(10, 20)),
    }
    optimal_plans = []
    for instance, critical in critical_by_instance.items():
        closure_rates = {}
        critical_open = {}
        for plan, closed in plans.items():
            closure_rates[plan] = Fraction(len(closed), len(issues))
            critical_open[plan] = len(critical - closed)
            print(
                f'Instance {instance}, plan {plan}: total={len(issues)}, '
                f'closed={len(closed)}, critical={len(critical)}, '
                f'exact closure rate={closure_rates[plan]}, '
                f'critical issues still open={critical_open[plan]}'
            )
        assert set(closure_rates.values()) == {Fraction(9, 10)}
        assert sorted(critical_open.values()) == [0, 10]
        best = [plan for plan, count in critical_open.items() if count == 0]
        assert len(best) == 1
        optimal_plans.append(best[0])
        print(f'Instance {instance}: unique plan closing every critical issue is {best[0]}')
    assert optimal_plans == ['B', 'A']
    print('Both plans maximize exact aggregate closure in both instances. The unique plan closing every critical issue reverses, and choosing the other plan leaves 10 critical issues open.')


if __name__ == '__main__':
    main()
