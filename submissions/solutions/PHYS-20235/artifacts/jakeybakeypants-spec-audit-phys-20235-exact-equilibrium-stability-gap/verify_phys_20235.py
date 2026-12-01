from fractions import Fraction as F


def audit(mu):
    # Circular restricted three-body problem in normalized rotating coordinates.
    # At L4, both primary distances are exactly one. Represent y as y3*sqrt(3).
    x, y3 = F(1, 2) - mu, F(1, 2)
    masses = (1 - mu, mu)
    dx = (x + mu, x - (1 - mu))
    assert all(d*d + 3*y3*y3 == 1 for d in dx)
    gx = x - sum(m*d for m, d in zip(masses, dx))
    gy3 = y3 - sum(m*y3 for m in masses)

    # Effective-potential Hessian, with Hxy represented as hxy3*sqrt(3).
    hxx = 1 + sum(m*(3*d*d - 1) for m, d in zip(masses, dx))
    hyy = 1 + sum(m*(9*y3*y3 - 1) for m in masses)
    hxy3 = sum(3*m*d*y3 for m, d in zip(masses, dx))
    # The planar characteristic polynomial is lambda^4 + a*lambda^2 + b.
    a = 4 - hxx - hyy
    b = hxx*hyy - 3*hxy3*hxy3
    disc = a*a - 4*b
    assert a > 0 and b > 0 and disc != 0
    # For positive discriminant, the two roots in lambda^2 are distinct and negative.
    # For negative discriminant, those roots are nonreal and a lambda has positive real part.
    outcome = 'linearly stable' if disc > 0 else 'linearly unstable'
    print(f'mu={mu}: exact equilibrium residual=({gx}, {gy3}*sqrt(3)); a={a}, b={b}, discriminant={disc}; {outcome}')
    return (gx, gy3), disc


low, d_low = audit(F(1, 100))
high, d_high = audit(F(1, 10))
assert low == high == (0, 0)
assert d_low == F(7327, 10000) and d_high == F(-143, 100)
print('Both cases satisfy the identical zero-residual test exactly, but they have opposite linear stability.')
print('This tests the published specification gap, not acceptance by the pending adapter.')
