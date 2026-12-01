from itertools import combinations

INITIAL_HABITAT = {0, 2, 3, 5}
EDGES = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (6, 7))
AREA = {1: 1, 4: 1, 6: 2, 7: 2}
BUDGET = 2  # Each candidate parcel costs one unit to restore.


def patches_connected(restored):
    habitat = INITIAL_HABITAT.union(restored)
    reached = {0}
    frontier = [0]
    while frontier:
        current = frontier.pop()
        for left, right in EDGES:
            if left == current and right in habitat and right not in reached:
                reached.add(right)
                frontier.append(right)
            elif right == current and left in habitat and left not in reached:
                reached.add(left)
                frontier.append(left)
    return int(5 in reached)


def restored_area(restored):
    return sum(AREA[parcel] for parcel in restored)


def main():
    baseline = (1, 4)
    feasible = list(combinations(AREA, BUDGET))
    area_winners = [plan for plan in feasible if restored_area(plan) > restored_area(baseline)]
    connectivity_winners = [plan for plan in feasible if patches_connected(plan)]
    area_optimum = max(feasible, key=restored_area)
    assert len(feasible) == 6
    assert len(area_winners) == 5
    assert connectivity_winners == [baseline]
    assert all(patches_connected(plan) == 0 for plan in area_winners)
    assert restored_area(area_optimum) == 2 * restored_area(baseline)
    print(f'Equal budget: {BUDGET} units for every plan')
    print(f'Baseline {baseline}: area gain {restored_area(baseline)}, focal patch connectivity {patches_connected(baseline)}')
    print(f'Area optimum {area_optimum}: area gain {restored_area(area_optimum)}, focal patch connectivity {patches_connected(area_optimum)}')
    print(f'All {len(area_winners)} of {len(feasible)} plans that beat the baseline on area leave the focal patches disconnected.')


if __name__ == '__main__':
    main()
