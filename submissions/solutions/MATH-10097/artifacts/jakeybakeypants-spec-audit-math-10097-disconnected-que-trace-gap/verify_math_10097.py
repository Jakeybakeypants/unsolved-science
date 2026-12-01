from fractions import Fraction


def component_mass(vector):
    a, b = vector
    return Fraction(a * a, a * a + b * b)


def audit_basis(label, basis):
    u, v = basis
    assert u[0] * v[0] + u[1] * v[1] == 0
    target = Fraction(1, 2)
    masses = [component_mass(w) for w in basis]
    pooled = sum(masses) / len(masses)
    worst = max(abs(mass - target) for mass in masses)
    print(f'{label}: masses={masses[0]}, {masses[1]}; pooled={pooled}; max basis error={worst}')
    assert pooled == target
    return worst


def main():
    # For any unit Laplace eigenfunction phi on a closed hyperbolic surface,
    # use the orthonormal coordinates (phi, 0) and (0, phi) on its two copies.
    # The Laplacian acts by the same scalar on both coordinates.
    # Integer vectors represent rays; component_mass divides by squared norm.
    print('Normalized Liouville mass on the first of two identical components: 1/2')
    assert audit_basis('Localized eigenbasis', ((1, 0), (0, 1))) == Fraction(1, 2)
    assert audit_basis('Balanced eigenbasis', ((1, 1), (1, -1))) == 0
    # Repeat the block for each vector of an eigenbasis on the original surface.
    # Every full spectral window has the same pooled value, regardless of multiplicity.
    print('The localized error is exactly 1/2 at every eigenvalue of the original surface.')
    print('Those eigenvalues are unbounded by the compact Laplacian spectral theorem.')


if __name__ == '__main__':
    main()
