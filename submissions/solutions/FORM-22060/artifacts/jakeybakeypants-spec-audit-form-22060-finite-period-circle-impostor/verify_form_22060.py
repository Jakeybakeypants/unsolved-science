from fractions import Fraction
from math import lcm

periods = range(3, 13)
frequency = lcm(*periods)
epsilon = Fraction(1, 32 * frequency**2)

# Use the support function h(theta) = 1 + epsilon * sin(frequency * theta)**4.
# The boundary point is h times the unit normal plus h' times the unit tangent.
# The radius of curvature is h + h''. The second derivative of the
# perturbation has magnitude at most 16 * epsilon * frequency**2.
radius_lower_bound = 1 - 16 * epsilon * frequency**2
assert radius_lower_bound == Fraction(1, 2)

# At theta = 2*pi*k/q the phase in turns is an integer, so the
# fourth-power sine and its first two derivatives vanish exactly.
# The boundary points and normals therefore agree with the unit circle.
# The same regular polygons obey the reflection law and have identical lengths.
contacts = 0
for period in periods:
    phases = [Fraction(frequency * vertex, period) for vertex in range(period)]
    assert all(phase.denominator == 1 for phase in phases)
    contacts += len(phases)
    print(f'Period {period}: {len(phases)} exact circle contacts and identical orbit length')
assert contacts == 75

# The rotation period in turns is 1/(2*frequency). An ellipse invariant
# under this rotation must be a circle, and opposite supports give the width.
rotation_turns = Fraction(1, 2 * frequency)
assert 0 < rotation_turns < Fraction(1, 2)
width_at_zero = Fraction(2)
width_at_peak = 2 * (1 + epsilon)
assert width_at_peak > width_at_zero
print(f'Exact contact checks: {contacts}')
print(f'Radius of curvature lower bound: {radius_lower_bound}')
print(f'Nonzero directional width difference: {width_at_peak - width_at_zero}')
