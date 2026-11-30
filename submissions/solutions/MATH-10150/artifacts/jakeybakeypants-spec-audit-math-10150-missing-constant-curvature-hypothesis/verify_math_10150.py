from fractions import Fraction


def dot(left, right):
    return sum(a * b for a, b in zip(left, right))


# On the two-torus, F(x,y) = (cos(y)cos(2x), cos(y)sin(2x),
# sin(y)cos(x), sin(y)sin(x)). Use the rotating orthonormal
# radial and angular bases of the two coordinate planes.
# For c=cos(y) and s=sin(y), E=4c^2+s^2 >= 1 and G=1.
# F_xx and F_yy are radial, while the normal is angular.
# The metric is diagonal, so the mean curvature vanishes everywhere.

def curvature_at(c, s):
    position = (c, 0, s, 0)
    dx = (0, 2*c, 0, s)
    dy = (-s, 0, c, 0)
    dxx = (-4*c, 0, -s, 0)
    dyy = (-c, 0, -s, 0)
    dxy = (0, -2*s, 0, c)
    normal = (0, -s, 0, 2*c)

    assert dot(position, position) == 1
    assert dot(dx, dy) == 0
    assert all(dot(normal, v) == 0 for v in (position, dx, dy))
    e = dot(dx, dx)
    g = dot(dy, dy)
    normal_squared = dot(normal, normal)
    assert e > 0 and g > 0 and normal_squared > 0
    hxx = dot(normal, dxx)
    hyy = dot(normal, dyy)
    hxy = dot(normal, dxy)
    assert hxx * g + hyy * e == 0
    # Gauss equation for scalar curvature in the unit three-sphere.
    return 2 + 2 * Fraction(hxx * hyy - hxy*hxy, e*g*normal_squared)


at_zero = curvature_at(1, 0)
at_half_pi = curvature_at(0, 1)
assert (at_zero, at_half_pi) == (Fraction(3, 2), Fraction(-6))
print(f'Scalar curvature at y=0: {at_zero}')
print(f'Scalar curvature at y=pi/2: {at_half_pi}')
print(f'Exact difference on one connected closed minimal immersion: {at_zero - at_half_pi}')
