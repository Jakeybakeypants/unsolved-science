from math import isqrt


def polynomial(radius_squared, outer_radius):
    return (radius_squared - 1) * (radius_squared - outer_radius ** 2)


def squared_distance_to_shells(radius, shell_radii):
    return min((radius - shell_radius) ** 2 for shell_radius in shell_radii)


def main():
    # Write s = x*x + y*y + z*z. Factoring the polynomial gives every real zero.
    # The two shells are regular because the derivative with respect to s
    # is nonzero at both roots and the gradient of s is nonzero there.
    # For a point of radius r, its distance to a sphere of radius t is
    # abs(r - t) by the reverse triangle inequality and radial projection.
    for outer_radius in (2, 10, 1000):
        target_radii = (1,)
        root_squares = (1, outer_radius ** 2)
        candidate_radii = tuple(isqrt(root) for root in root_squares)
        assert all(radius ** 2 == root for radius, root in zip(candidate_radii, root_squares))
        assert all(polynomial(root, outer_radius) == 0 for root in root_squares)
        assert all(2 * root - 1 - outer_radius ** 2 != 0 for root in root_squares)
        forward_squared = max(squared_distance_to_shells(radius, candidate_radii) for radius in target_radii)
        reverse_squared = max(squared_distance_to_shells(radius, target_radii) for radius in candidate_radii)
        hausdorff = isqrt(max(forward_squared, reverse_squared))
        assert forward_squared == 0
        assert reverse_squared == (outer_radius - 1) ** 2
        assert hausdorff == outer_radius - 1
        print(f'R={outer_radius}: exact residual on entire target=0, target-to-candidate distance=0, Hausdorff distance={hausdorff}')


if __name__ == '__main__':
    main()
