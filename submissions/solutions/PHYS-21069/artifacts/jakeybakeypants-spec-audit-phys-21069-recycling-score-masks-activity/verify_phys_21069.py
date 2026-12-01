def measure(inventory, selected):
    total_mass = sum(mass for mass, activity in inventory)
    total_activity = sum(activity for mass, activity in inventory)
    recycled_mass = sum(inventory[i][0] for i in selected)
    recycled_activity = sum(inventory[i][1] for i in selected)
    retained_mass = sum(mass for i, (mass, activity) in enumerate(inventory) if i not in selected)
    retained_activity = sum(activity for i, (mass, activity) in enumerate(inventory) if i not in selected)
    assert recycled_mass + retained_mass == total_mass
    assert recycled_activity + retained_activity == total_activity
    return recycled_mass / total_mass, recycled_activity, retained_mass


def main():
    inventory = [(10, 10)] * 80 + [(10, 100000)] * 20
    activity_cap = 1000
    baseline = measure(inventory, set(range(60)))
    capped_route = measure(inventory, set(range(80)))
    over_cap_route = measure(inventory, set(range(60)) | set(range(80, 100)))
    assert baseline[0] < capped_route[0] == over_cap_route[0]
    assert capped_route[2] == over_cap_route[2]
    assert max(baseline[1], capped_route[1]) <= activity_cap < over_cap_route[1]
    print('Deterministic toy benchmark: mass recovery score, with a separate illustrative recycling-stream activity cap')
    for label, (score, activity, retained_mass) in [('baseline', baseline), ('cap-compliant', capped_route), ('over-cap', over_cap_route)]:
        print(f'{label}: recovery={score:.1%}, recycled activity={activity:,} Bq, retained mass={retained_mass} kg, beats baseline={score > baseline[0]}, meets toy cap={activity <= activity_cap}')
    print(f'Identical winning recovery scores and retained masses; recycled activity differs by a factor of {over_cap_route[1] / capped_route[1]:,.2f}.')


if __name__ == '__main__':
    main()
