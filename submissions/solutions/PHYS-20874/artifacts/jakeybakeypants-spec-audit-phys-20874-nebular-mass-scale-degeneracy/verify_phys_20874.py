from fractions import Fraction as Q


def observables(radius, distance, filling, density):
    # Optically thin sphere with homogeneous clump emissivity.
    # Homologous expansion gives v_los / v_edge = z / radius,
    # where z is measured from the ray's closest approach to the center.
    # These two emissivity laws are illustrative, not calibrated lines.
    emissivities = (density**2, density**2 / (1 + density / Q(2000)))
    edges = (Q(-1), Q(-1, 2), Q(0), Q(1, 2), Q(1))
    pixels = []
    for t in (Q(0), Q(1, 4), Q(1, 2), Q(3, 4), Q(1)):
        impact = 2 * t / (1 + t*t)
        half_chord = (1 - t*t) / (1 + t*t)
        assert impact**2 + half_chord**2 == 1
        sin_angle = (radius / distance) * impact
        for emissivity in emissivities:
            for lo, hi in zip(edges, edges[1:]):
                width = max(Q(0), min(hi, half_chord) - max(lo, -half_chord))
                pixels.append((sin_angle, filling * emissivity * radius * width))
    return tuple(pixels)


a = (Q(1, 10), Q(1000), Q(1, 2), Q(1000))
b = (Q(2, 5), Q(4000), Q(1, 8), Q(1000))
r1, d1, f1, n1 = a
r2, d2, f2, n2 = b
# These invariants establish equality for all rays and velocity bins,
# not just the rational sample below. Edge speeds are held equal.
assert r1 / d1 == r2 / d2
assert f1 * r1 == f2 * r2
assert n1 == n2
p1, p2 = observables(*a), observables(*b)
assert p1 == p2 and any(value > 0 for _, value in p1)
# Mass divided by the common factor 4 pi times mean mass per electron / 3.
m1, m2 = n1 * f1 * r1**3, n2 * f2 * r2**3
assert m2 / m1 == 16
# Any single estimate from the shared data has this minimax relative error.
error_floor = (m2 - m1) / (m2 + m1)
assert error_floor == Q(15, 17)
print(f'Matching angular and velocity bins across two lines: {len(p1)}')
print(f'Maximum absolute brightness discrepancy: {max(abs(x[1] - y[1]) for x, y in zip(p1, p2))}')
print(f'Normalized ionized masses: {m1} and {m2}; ratio: {m2 / m1}')
print(f'Minimum worst-case relative mass error from the shared data: {error_floor} ({float(error_floor):.2%})')
