from collections import Counter


def observables(population):
    # Each molecule is unmodified or bears one chain at lysine A or B.
    # Equal-length chains with the same linkage add the same elemental
    # composition at either site. Chain length thus labels the intact
    # mass class for this fixed protein and these three states.
    mass_classes = Counter()
    for (site, length), count in population.items():
        mass_classes[length] += count
    total = sum(population.values())
    phosphate_units = sum(length * count for length, count in mass_classes.items())
    site_a_count = sum(count for (site, length), count in population.items() if site == 'A')
    return dict(sorted(mass_classes.items())), phosphate_units, site_a_count, total


def main():
    first = {('none', 0): 200, ('A', 10): 720, ('B', 10): 80}
    second = {('none', 0): 200, ('A', 10): 80, ('B', 10): 720}
    masses1, phosphate1, a1, n1 = observables(first)
    masses2, phosphate2, a2, n2 = observables(second)
    assert masses1 == masses2 == {0: 200, 10: 800}
    assert phosphate1 == phosphate2 == 8000
    assert n1 == n2 == 1000
    assert (a1, a2) == (720, 80)
    print('Ideal intact-mass class counts by added chain length:', masses1, 'vs', masses2)
    print('Total attached phosphate units:', phosphate1, 'vs', phosphate2)
    print(f'Lysine A occupancy: {100 * a1 / n1:.1f}% vs {100 * a2 / n2:.1f}%')
    print(f'Occupancy gap: {100 * abs(a1 - a2) / n1:.1f} percentage points')
    print(f'Minimum worst-case error for any shared point estimate: {50 * abs(a1 - a2) / n1:.1f} percentage points')


if __name__ == '__main__':
    main()
