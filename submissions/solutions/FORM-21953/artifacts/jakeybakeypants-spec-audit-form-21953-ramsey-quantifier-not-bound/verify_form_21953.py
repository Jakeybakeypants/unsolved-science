from itertools import combinations


def edge_bits(n):
    return {edge: 1 << i for i, edge in enumerate(combinations(range(n), 2))}


def clique_masks(n, k, bits):
    return [sum(bits[edge] for edge in combinations(vertices, 2))
            for vertices in combinations(range(n), k)]


def forces_on_coloring(red, full, red_masks, blue_masks):
    blue = full ^ red
    return (any(red & mask == mask for mask in red_masks)
            or any(blue & mask == mask for mask in blue_masks))


def census(n):
    bits = edge_bits(n)
    total = 1 << len(bits)
    triangles = clique_masks(n, 3, bits)
    hits = sum(forces_on_coloring(red, total - 1, triangles, triangles)
               for red in range(total))
    return hits, total


five = census(5)
six = census(6)
assert five == (1012, 1024)
assert six == (32768, 32768)
print(f'K5, targets (3,3): {five[0]}/{five[1]} colorings hit; existential true, universal false')
print(f'K6, targets (3,3): {six[0]}/{six[1]} colorings hit; therefore R(3,3) = 6')

n = 8
bits = edge_bits(n)
full = (1 << len(bits)) - 1
triangles = clique_masks(n, 3, bits)
fours = clique_masks(n, 4, bits)
red = sum(bit for (i, j), bit in bits.items() if j - i in (1, 4, 7))
red_triangles = sum(red & mask == mask for mask in triangles)
blue_fours = sum((full ^ red) & mask == mask for mask in fours)
assert (red_triangles, blue_fours) == (0, 0)
assert forces_on_coloring(full, full, triangles, fours)
assert not forces_on_coloring(red, full, triangles, fours)
print(f'K8, targets (3,4): all-red coloring has {len(triangles)} red triangles')
print(f'K8, same targets: counterexample has {red_triangles} red triangles and {blue_fours} blue K4s')

# In a hypothetical avoiding coloring of K9, a vertex has at most
# three red neighbors: four would form a blue K4 or give a red triangle.
# It has at most five blue neighbors: six force a red triangle or a
# blue triangle by the exhaustive K6 check. The latter extends to a blue K4.
n = 9
max_blue_degree = 5
max_red_degree = 3
possible_red_degrees = list(range(n - 1 - max_blue_degree, max_red_degree + 1))
assert possible_red_degrees == [3]
red_degree_sum = n * possible_red_degrees[0]
assert red_degree_sum % 2 == 1
print(f'K9: any avoiding coloring would have red degree sum {red_degree_sum}, but every graph has even degree sum')
print('R(3,4) = 9: checking one coloring gives a false upper bound of 8')
