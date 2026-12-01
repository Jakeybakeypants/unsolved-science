from itertools import combinations


def main():
    packages = {'A': (100, 0), 'B': (90, 0), 'C': (30, 30), 'D': (29, 29)}
    budget = 3
    core_cost = 1
    rows = {}
    for size in range(len(packages) + 1):
        for chosen in combinations(packages, size):
            cost = core_cost + size if chosen else 0
            if cost <= budget:
                values = tuple(sum(packages[name][i] for name in chosen) for i in range(2))
                rows[chosen] = (values, sum(values), min(values))

    assert len(rows) == 11
    best_total = max(row[1] for row in rows.values())
    best_floor = max(row[2] for row in rows.values())
    total_winners = [chosen for chosen, row in rows.items() if row[1] == best_total]
    floor_winners = [chosen for chosen, row in rows.items() if row[2] == best_floor]
    assert total_winners == [('A', 'B')]
    assert floor_winners == [('C', 'D')]
    total_row = rows[total_winners[0]]
    floor_row = rows[floor_winners[0]]
    total_loss = best_total - floor_row[1]
    floor_loss = best_floor - total_row[2]
    assert (best_total, best_floor, total_loss, floor_loss) == (190, 59, 72, 59)
    print(f'Enumerated {len(rows)} feasible portfolios using exact integers')
    print(f'Unique total-value optimum A+B: variant values {total_row[0]}, total {total_row[1]}, minimum {total_row[2]}')
    print(f'Unique minimum-value optimum C+D: variant values {floor_row[0]}, total {floor_row[1]}, minimum {floor_row[2]}')
    print(f'Using the total-value certificate for the minimum-value objective loses {floor_loss} of {best_floor} units (100%)')
    print(f'Using the minimum-value certificate for the total-value objective loses {total_loss} of {best_total} units')
    print('Specification counterexample only: no catalog adapter is invoked')


if __name__ == '__main__':
    main()
