from math import acos, degrees, isclose


def angle(cosine):
    return degrees(acos(cosine))


def main():
    roughness_ratio = 2.0
    solid_fraction = 0.5
    measured_cosine = -0.5
    measured_angle = angle(measured_cosine)

    young_cosine_wenzel = measured_cosine / roughness_ratio
    young_cosine_cassie = (measured_cosine + 1.0) / solid_fraction - 1.0
    wenzel_apparent = angle(roughness_ratio * young_cosine_wenzel)
    cassie_apparent = angle(solid_fraction * (young_cosine_cassie + 1.0) - 1.0)

    wenzel_residual = abs(wenzel_apparent - measured_angle)
    cassie_residual = abs(cassie_apparent - measured_angle)
    smooth_wenzel = angle(young_cosine_wenzel)
    smooth_cassie = angle(young_cosine_cassie)
    smooth_gap = abs(smooth_wenzel - smooth_cassie)

    assert isclose(wenzel_residual, 0.0, abs_tol=1e-12)
    assert isclose(cassie_residual, 0.0, abs_tol=1e-12)
    assert smooth_gap > 14.0
    print(f'Synthetic textured-surface measurement: {measured_angle:.6f} degrees')
    print(f'Wenzel apparent-angle residual: {wenzel_residual:.6f} degrees')
    print(f'Cassie-Baxter apparent-angle residual: {cassie_residual:.6f} degrees')
    print(f'Predicted smooth-control angles: {smooth_wenzel:.6f} vs {smooth_cassie:.6f} degrees')
    print(f'Smooth-control prediction gap: {smooth_gap:.6f} degrees')


if __name__ == '__main__':
    main()
