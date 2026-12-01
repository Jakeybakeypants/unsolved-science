from collections import Counter


def displacement_counts(points):
    return Counter(
        (ax - bx, ay - by, az - bz)
        for ax, ay, az in points
        for bx, by, bz in points
    )


def signed_volume_times_six(points):
    origin = points[0]
    u, v, w = [
        tuple(value - base for value, base in zip(point, origin))
        for point in points[1:4]
    ]
    return (
        u[0] * (v[1] * w[2] - v[2] * w[1])
        - u[1] * (v[0] * w[2] - v[2] * w[0])
        + u[2] * (v[0] * w[1] - v[1] * w[0])
    )


# Idealized equal scatterers on a helix, labeled in axial order.
ring = [(1, 0), (0, 1), (-1, 0), (0, -1)]
helix = [(x, y, z) for z, (x, y) in enumerate(ring * 2)]
mirror = [(-x, -y, -z) for x, y, z in helix]
reference = displacement_counts(helix)
candidate = displacement_counts(mirror)
# Intensity is the Fourier transform of these ordered-pair counts.
bins = reference.keys() | candidate.keys()
error = sum(abs(reference[k] - candidate[k]) for k in bins)
reference_sign = signed_volume_times_six(helix)
candidate_sign = signed_volume_times_six(mirror)
assert error == 0
assert reference_sign == 4 and candidate_sign == -4
print(f'Pair-count L1 error across {len(bins)} displacement bins: {error}')
print('Predicted kinematic intensity difference: exactly zero at every scattering vector')
print(f'Signed tetrahedral volumes times six: {reference_sign:+d} versus {candidate_sign:+d}')
