from fractions import Fraction as F


def minkowski(a, b):
    return -a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def tangent(p, q):
    # Project q to the tangent plane at p on the unit hyperboloid.
    pq = minkowski(p, q)
    return tuple(qi + pq * pi for pi, qi in zip(p, q))


def angle_data(p, q, r, scale):
    u, v = tangent(p, q), tangent(p, r)
    s = scale * scale
    uu = s * minkowski(u, u)
    vv = s * minkowski(v, v)
    uv = s * minkowski(u, v)
    assert uu > 0 and vv > 0
    return (int(uv > 0) - int(uv < 0), uv * uv / (uu * vv))


points = ((F(1), F(0), F(0)), (F(5, 3), F(4, 3), F(0)),
          (F(5, 3), F(0), F(4, 3)))
assert all(p[0] > 0 and minkowski(p, p) == -1 for p in points)
p, q, r = points
results = []
for scale in (F(1), F(100)):
    angles = (angle_data(p, q, r, scale), angle_data(q, p, r, scale),
              angle_data(r, p, q, scale))
    # Scaling the unit hyperbolic metric by scale squared divides K by it.
    curvature = -F(1) / (scale * scale)
    results.append((angles, curvature))
    print(f'L={scale}: (cosine sign, cosine squared) = {angles}; K={curvature}')

(a, ka), (b, kb) = results
assert a == b == ((0, F(0)), (1, F(25, 34)), (1, F(25, 34)))
assert ka != kb and abs(ka / kb) == 10000
print(f'Exact angle triples agree; curvature magnitudes differ by {abs(ka / kb)}.')
print('This is a mathematical counterexample to angle-only scale identification, not a test of a deployed verifier.')
