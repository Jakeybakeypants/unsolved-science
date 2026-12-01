from fractions import Fraction as Q
from itertools import permutations


def zero_map(x):
    return Q(0)


def tent_map(x):
    return max(Q(0), 1 - 32 * abs(x - Q(1, 32)))


def squared_sides(mapping, x, y):
    tx, ty = mapping(x), mapping(y)
    assert tx != x and ty != y
    return (tx - ty) ** 2, abs(x - tx) * abs(y - ty) / 4


def main():
    grid = [Q(i, 8) for i in range(-8, 9)]
    assert all(zero_map(x) == tent_map(x) for x in grid)
    checked = 0
    for x, y in permutations(grid, 2):
        if tent_map(x) == x or tent_map(y) == y:
            continue
        for mapping in (zero_map, tent_map):
            lhs, rhs = squared_sides(mapping, x, y)
            assert lhs <= rhs
        checked += 1
    assert checked == 240
    x, y = Q(1, 32), Q(1, 16)
    lhs, rhs = squared_sides(tent_map, x, y)
    assert (lhs, rhs) == (Q(1), Q(31, 2048))
    assert lhs > rhs
    print(f'Both maps pass all {checked} eligible ordered grid pairs exactly.')
    print(f'Tent map at x={x}, y={y}: squared left side={lhs}, squared bound={rhs}, ratio={lhs / rhs}.')


if __name__ == '__main__':
    main()
