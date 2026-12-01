from fractions import Fraction as F


def support(spectrum, direction):
    x, y = direction
    return max(abs(qx * x + qy * y) / mass for qx, qy, mass in spectrum)


axes = ((1, 0), (0, 1))
spectrum = ((1, 0, F(5, 6)), (0, 1, F(5, 6)))
direction = (F(3, 5), F(4, 5))
assert sum(component ** 2 for component in direction) == 1
axis_scores = tuple(support(spectrum, axis) for axis in axes)
directional_score = support(spectrum, direction)
assert axis_scores == (F(6, 5), F(6, 5))
assert all(score > 1 for score in axis_scores)
assert directional_score == F(24, 25) < 1

# A comparison spectrum has the same axial scores and contains the disk.
comparison = spectrum + ((1, 1, F(5, 6)), (1, -1, F(5, 6)))
assert tuple(support(comparison, axis) for axis in axes) == axis_scores
corners = {(sign * qx / mass, sign * qy / mass)
           for qx, qy, mass in comparison[2:] for sign in (-1, 1)}
radius = F(6, 5)
assert corners == {(x, y) for x in (-radius, radius) for y in (-radius, radius)}
assert radius >= 1
print(f'Both spectra have exact axial support {axis_scores[0]} and {axis_scores[1]}')
print(f'First spectrum has support {directional_score} along (3/5, 4/5), below the unit threshold by {1 - directional_score}')
print(f'Comparison hull contains the square [-{radius}, {radius}] squared and therefore the unit disk')
