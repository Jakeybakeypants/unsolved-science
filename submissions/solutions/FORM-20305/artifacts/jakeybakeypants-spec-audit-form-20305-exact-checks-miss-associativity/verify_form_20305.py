from fractions import Fraction
from itertools import product


def local_operation(x, y):
    return x * y * (x + y - x * y)


def patched_min(x, y, width):
    if x <= width and y <= width:
        return width * local_operation(x / width, y / width)
    return min(x, y)


def associativity_sides(operation, x, y, z):
    return operation(operation(x, y), z), operation(x, operation(y, z))


def main():
    subdivisions = 16
    width = Fraction(1, subdivisions)
    grid = [i * width for i in range(subdivisions + 1)]

    def candidate(x, y):
        return patched_min(x, y, width)

    pair_count = 0
    for x, y in product(grid, repeat=2):
        assert candidate(x, y) == min(x, y)
        pair_count += 1

    triple_count = 0
    for x, y, z in product(grid, repeat=3):
        left, right = associativity_sides(candidate, x, y, z)
        assert left == right
        triple_count += 1

    witness = (width / 2, width / 2, 3 * width / 4)
    assert all(point not in grid for point in witness)
    left, right = associativity_sides(candidate, *witness)
    gap = left - right
    assert gap == Fraction(51, 262144)
    print(f'Matches min on all {pair_count} grid pairs')
    print(f'Passes all {triple_count} grid associativity checks in exact arithmetic')
    print(f'Off-grid witness {tuple(str(point) for point in witness)}')
    print(f'Exact left value {left}, right value {right}, gap {gap}')


if __name__ == '__main__':
    main()
