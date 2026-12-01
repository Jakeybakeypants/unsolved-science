from collections import defaultdict
from fractions import Fraction


def fuse(first, second, regions):
    combined = defaultdict(Fraction)
    for left, left_mass in first.items():
        for right, right_mass in second.items():
            intersection = regions[left] & regions[right]
            destination = intersection if intersection else regions[left] | regions[right]
            combined[destination] += left_mass * right_mass
    assert sum(combined.values()) == 1
    assert all(region and mass >= 0 for region, mass in combined.items())
    return combined


def belief(combined, event):
    return sum(mass for region, mass in combined.items() if region & event == region)


def main():
    first = {'A': Fraction(3, 4), 'B': Fraction(1, 4)}
    second = {'A': Fraction(1, 4), 'B': Fraction(3, 4)}
    assert sum(first.values()) == sum(second.values()) == 1

    # Bits represent the A-only, B-only, and shared regions.
    free = {'A': 0b101, 'B': 0b110}
    exclusive = {'A': 0b001, 'B': 0b010}
    free_mass = fuse(first, second, free)
    exclusive_mass = fuse(first, second, exclusive)
    overlap_mass = free_mass[free['A'] & free['B']]
    union_mass = exclusive_mass[exclusive['A'] | exclusive['B']]
    free_belief = belief(free_mass, free['A'])
    exclusive_belief = belief(exclusive_mass, exclusive['A'])
    gap = free_belief - exclusive_belief

    assert overlap_mass == union_mass == Fraction(5, 8)
    assert free_belief == Fraction(13, 16)
    assert exclusive_belief == Fraction(3, 16)
    assert gap == Fraction(5, 8)
    print(f'Free DSm model: m(A intersect B) = {overlap_mass}, Bel(A) = {free_belief}')
    print(f'Mutually exclusive hybrid model: m(A union B) = {union_mass}, Bel(A) = {exclusive_belief}')
    print(f'Same source masses, exact difference in Bel(A) = {gap}')


if __name__ == '__main__':
    main()
