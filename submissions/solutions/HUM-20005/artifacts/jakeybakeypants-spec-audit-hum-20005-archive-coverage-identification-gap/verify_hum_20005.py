from fractions import Fraction
from itertools import product


def main():
    events_per_period = 100
    documented_outcomes = (1,) * 5 + (0,) * 5
    archive = (documented_outcomes, documented_outcomes)
    undocumented = events_per_period - len(documented_outcomes)
    archived_change = Fraction(sum(archive[1]), len(archive[1])) - Fraction(sum(archive[0]), len(archive[0]))

    def population_change(earlier, later):
        return Fraction(sum(later) - sum(earlier), events_per_period)

    positive_world = (archive[0] + (0,) * undocumented, archive[1] + (1,) * undocumented)
    negative_world = (archive[0] + (1,) * undocumented, archive[1] + (0,) * undocumented)
    for world in (positive_world, negative_world):
        assert all(len(period) == events_per_period for period in world)
        assert tuple(period[:len(documented_outcomes)] for period in world) == archive

    changes = {
        Fraction(later - earlier, events_per_period)
        for earlier, later in product(range(undocumented + 1), repeat=2)
    }
    lower, upper = min(changes), max(changes)
    assert archived_change == 0
    assert population_change(*negative_world) == lower == Fraction(-9, 10)
    assert population_change(*positive_world) == upper == Fraction(9, 10)
    assert len(changes) == 181
    print(f'Identical archive in both worlds: {len(documented_outcomes)}/{events_per_period} events observed per period')
    print(f'Reproducible change in documented event rates: {float(archived_change):+.0%}')
    print(f'Sharp bounds on population change: {float(lower) * 100:+.0f} to {float(upper) * 100:+.0f} percentage points')
    print(f'Distinct compatible population changes: {len(changes)}')


if __name__ == '__main__':
    main()
