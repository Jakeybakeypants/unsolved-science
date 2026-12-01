from fractions import Fraction

# The inequalities -z <= 0 and z <= 1 leave x and y unrestricted.
facet_heights = (Fraction(0), Fraction(1))
lower, upper = facet_heights
midpoint = (lower + upper) / 2
interior_ball_radius = min(midpoint - lower, upper - midpoint)
assert interior_ball_radius == Fraction(1, 2)

# Any linear functional with a nonzero x or y coefficient is unbounded
# above on the slab. Its only supporting planes are therefore z=0 and z=1.
# A shared edge would need to satisfy both plane equations.
facet_distance = upper - lower
edge_hinges = int(lower == upper)
components = len(facet_heights) - edge_hinges
assert facet_distance == 1 and edge_hinges == 0 and components == 2
print(f'Interior ball radius = {interior_ball_radius}, so the slab is full-dimensional')
print(f'Facets = {len(facet_heights)}, exact distance between facets = {facet_distance}')
print(f'Edge hinges = {edge_hinges}, facet adjacency components = {components}')
print('A connected edge-unfolding cannot retain both facets.')
