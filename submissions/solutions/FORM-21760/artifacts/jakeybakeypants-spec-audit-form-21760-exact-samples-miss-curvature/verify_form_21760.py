from fractions import Fraction as F

# This is a counterexample to finite pointwise checks, not a live adapter test.
points = [(F(0), F(0)), (F(1, 3), F(0)), (F(0), F(1, 2)),
          (F(3, 5), F(0)), (F(3, 5), F(4, 5)), (F(1), F(0))]
samples = {x*x + y*y for x, y in points}
assert all(0 <= s <= 1 for s in samples)
roots = sorted(samples | {F(1)})


def jet(s):
    # p(s) = (1/4) times the product of (s-a)^3 over roots a.
    p, d, dd = F(1, 4), F(0), F(0)
    for a in roots:
        for k in range(3):
            t = s - a
            p, d, dd = p*t, d*t + p, dd*t + 2*d
    return p, d, dd


def residual(s):
    # Mean-curvature equation numerator for z = p(x*x + y*y).
    _, d, dd = jet(s)
    return 4*(d + s*dd + 2*s*d**3)


assert all(jet(s) == (0, 0, 0) and residual(s) == 0 for s in samples)
assert jet(F(1)) == (0, 0, 0)
print('Exact matches to the flat disk through second order:', len(points))
print('On the whole rim: p(1) = p_prime(1) = 0, so the rim is on the sphere and the radial conormal is unchanged.')
print('For 0 <= s < 1: squared distance is at most s + (1-s)^6/16 < 1.')

degree = 3*len(roots)
# The residual has degree 3*degree - 2: its cubic-derivative term cannot cancel.
# Test more distinct interior squared radii than that degree guarantees roots.
xs = [F(k, 3*degree) for k in range(1, 3*degree)]
x = max(xs, key=lambda q: abs(residual(q*q)))
s = x*x
r = residual(s)
assert s not in samples and r != 0
assert s + jet(s)[0]**2 < 1
print('Interior witness (x, y):', (str(x), '0'))
print('Exact nonzero mean-curvature numerator:', r)
