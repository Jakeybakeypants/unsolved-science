#!/usr/bin/env python3
from fractions import Fraction as Q


def stiffness(shear_modulus):
    # Engineering strain coordinates are xx, yy, zz, yz, xz, xy.
    return (
        (210, 70, 70, 0, 0, 0),
        (70, 210, 70, 0, 0, 0),
        (70, 70, 210, 0, 0, 0),
        (0, 0, 0, shear_modulus, 0, 0),
        (0, 0, 0, 0, shear_modulus, 0),
        (0, 0, 0, 0, 0, shear_modulus),
    )


def stress(matrix, strain):
    return tuple(sum(c * e for c, e in zip(row, strain)) for row in matrix)


reference = stiffness(70)
candidate = stiffness(7)
for matrix in (reference, candidate):
    # The normal block has form 140 I + 70 J, where J is all ones.
    eigenvalues = (140, 140, 350, *(matrix[i][i] for i in range(3, 6)))
    assert min(eigenvalues) > 0
    print(f'Stiffness eigenvalues in engineering coordinates: {eigenvalues}')

# Equality on a basis proves equality on the entire diagonal-strain subspace.
normal_basis = [tuple(Q(i == j) for i in range(6)) for j in range(3)]
errors = [
    abs(a - b)
    for strain in normal_basis
    for a, b in zip(stress(reference, strain), stress(candidate, strain))
]
assert max(errors) == 0
print(f'Maximum exact stress discrepancy on the normal-strain basis: {max(errors)}')
print('The full stress response therefore agrees at every diagonal strain.')

xy_shear = (0, 0, 0, 0, 0, Q(1, 100))
reference_xy = stress(reference, xy_shear)[5]
candidate_xy = stress(candidate, xy_shear)[5]
relative_error = abs(reference_xy - candidate_xy) / reference_xy
assert reference_xy == Q(7, 10)
assert candidate_xy == Q(7, 100)
assert relative_error == Q(9, 10)
print(f'At 1% engineering xy shear, reference stress is {reference_xy} and candidate stress is {candidate_xy}.')
print(f'Shear stress differs by a factor of {reference_xy / candidate_xy}, a {100 * relative_error}% relative error.')
