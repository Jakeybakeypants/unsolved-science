from fractions import Fraction
from math import isqrt

# Integer coordinates in quarter units on the unit square.
a, b, c, d = (0, 0), (4, 0), (4, 4), (0, 4)
o = (2, 2)
square = {a, b, c, d}
three_sides = [(a, b), (a, d), (b, c)]
diagonals = [(p, o) for p in (a, b, c, d)]
leaky = [(a, b), (d, c), (a, (0, 2)), (b, (4, 2))]


def vertices(edges):
    return {p for edge in edges for p in edge}


def certify_opaque(edges):
    # A connected union containing all four corners projects onto the
    # full square projection in every direction, including at tangencies.
    points = vertices(edges)
    assert square <= points
    assert all(0 <= x <= 4 and 0 <= y <= 4 for x, y in points)
    reached = {a}
    for _ in points:
        for p, q in edges:
            if p in reached or q in reached:
                reached.update((p, q))
    assert reached == points


def squared_edge_length(edge):
    (x, y), (u, v) = edge
    return (x - u)**2 + (y - v)**2


def rational_length(edges):
    total = 0
    for edge in edges:
        s = squared_edge_length(edge)
        r = isqrt(s)
        assert r * r == s
        total += r
    return Fraction(total, 4)


# Within each example, segment interiors are disjoint, so lengths add.
certify_opaque(three_sides)
certify_opaque(diagonals)
old_length = rational_length(three_sides)
edge_squares = {squared_edge_length(edge) for edge in diagonals}
assert len(edge_squares) == 1
new_length_squared = Fraction(len(diagonals)**2 * edge_squares.pop(), 16)
assert new_length_squared == 8 < old_length**2 == 9
print(f'Both candidates are opaque for every line. Squared lengths: {new_length_squared} < {old_length**2}.')
print(f'The exact feasible length-{old_length} certificate cannot certify a minimum.')

# The leaky union has the same convex hull and length as three_sides.
assert square <= vertices(leaky)
assert all(0 <= x <= 4 and 0 <= y <= 4 for x, y in vertices(leaky))
assert rational_length(leaky) == old_length
witness_y = 3
assert 0 < witness_y < 4
assert all(not min(p[1], q[1]) <= witness_y <= max(p[1], q[1]) for p, q in leaky)
print(f'Same square hull and same length {old_length}, but the leaky union misses y = {Fraction(witness_y, 4)}.')
