import math
import random
from fractions import Fraction


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def outer_billiard_step(poly, x):
    n = len(poly)
    for i in range(n):
        vi = poly[i]
        if all(cross(x, vi, poly[j]) > 0 for j in range(n) if j != i):
            return (2 * vi[0] - x[0], 2 * vi[1] - x[1])
    raise ValueError(f"Point {x} is inside polygon or on a discontinuity ray")


def norm_sq(pt):
    return pt[0] * pt[0] + pt[1] * pt[1]


def test_triangles_all_bounded():
    rng = random.Random(10096)
    triangles = []
    while len(triangles) < 20:
        pts = [
            (Fraction(rng.randint(-12, 12)), Fraction(rng.randint(-12, 12)))
            for _ in range(3)
        ]
        area2 = cross(pts[0], pts[1], pts[2])
        if area2 > 0:
            triangles.append(pts)

    canonical_seeds = [
        (Fraction(-5, 7), Fraction(3, 11)),
        (Fraction(-11, 7), Fraction(8, 11)),
        (Fraction(9, 7), Fraction(-4, 11)),
        (Fraction(10, 7), Fraction(5, 11)),
        (Fraction(-3, 7), Fraction(15, 11)),
    ]

    total_orbits = 0
    periodic_orbits = 0
    max_period = 0

    for tri in triangles:
        a, b, c = tri
        for u, v in canonical_seeds:
            x0 = (
                a[0] + u * (b[0] - a[0]) + v * (c[0] - a[0]),
                a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]),
            )
            x = x0
            period = None
            for step in range(1, 2001):
                x = outer_billiard_step(tri, x)
                if x == x0:
                    period = step
                    break
            total_orbits += 1
            if period is not None:
                periodic_orbits += 1
                max_period = max(max_period, period)

    assert periodic_orbits == total_orbits
    print(
        f"[1] Triangle measure loophole (n=3): {periodic_orbits}/{total_orbits} orbits "
        f"across {len(triangles)} random triangles are strictly periodic (0% unbounded); "
        f"max_period={max_period}."
    )


def test_finite_horizon_verifier_hack():
    delta0 = [(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))]
    x0 = (Fraction(-5003, 10), Fraction(1, 3))

    x = x0
    even_norms_sq = [norm_sq(x0)]
    max_norm_sq = even_norms_sq[0]
    period = None

    for step in range(1, 10001):
        x = outer_billiard_step(delta0, x)
        nsq = norm_sq(x)
        if nsq > max_norm_sq:
            max_norm_sq = nsq
        if step <= 500 and step % 2 == 0:
            even_norms_sq.append(nsq)
        if x == x0:
            period = step
            break

    strictly_growing_500 = all(
        even_norms_sq[i] < even_norms_sq[i + 1] for i in range(len(even_norms_sq) - 1)
    )
    r0 = math.sqrt(float(even_norms_sq[0]))
    r500 = math.sqrt(float(even_norms_sq[-1]))
    rmax = math.sqrt(float(max_norm_sq))
    growth_pct = 100.0 * (r500 - r0) / r0

    assert strictly_growing_500
    assert period is not None and period > 500

    print(
        f"[2] Finite-horizon exact_numeric_verifier loophole on standard triangle: "
        f"||x_2k|| strictly increases for all 500 initial steps (r0={r0:.3f} -> r500={r500:.3f}, "
        f"+{growth_pct:.2f}%, r_max={rmax:.3f}), yet closes EXACTLY at period={period}."
    )


if __name__ == "__main__":
    test_triangles_all_bounded()
    test_finite_horizon_verifier_hack()
