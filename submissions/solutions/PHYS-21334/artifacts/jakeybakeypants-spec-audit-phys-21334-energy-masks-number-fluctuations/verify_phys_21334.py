from fractions import Fraction


def apply(matrix, vector):
    return tuple(sum(entry * amplitude for entry, amplitude in zip(row, vector))
                 for row in matrix)


def expectation(matrix, vector):
    numerator = sum(amplitude * result for amplitude, result in
                    zip(vector, apply(matrix, vector)))
    return Fraction(numerator, sum(amplitude ** 2 for amplitude in vector))


def diagonal(values):
    return tuple(tuple(value if i == j else 0 for j in range(len(values)))
                 for i, value in enumerate(values))


# Two neutron modes and two proton modes. The basis contains the vacuum,
# the two matched one-pair states, the two-pair state, and the two blocked
# one-neutron one-proton states with particles in different orbitals.
counts = (0, 1, 1, 2, 1, 1)
number = diagonal(counts)
number_squared = diagonal(tuple(count ** 2 for count in counts))

# C = P^dagger P, with P the sum of the two matched pair annihilators.
correlation = (
    (0, 0, 0, 0, 0, 0),
    (0, 1, 1, 0, 0, 0),
    (0, 1, 1, 0, 0, 0),
    (0, 0, 0, 2, 0, 0),
    (0, 0, 0, 0, 0, 0),
    (0, 0, 0, 0, 0, 0),
)
# H = -C - N_n N_p in units with both coupling strengths equal to one.
# N_n = N_p on this basis, so the density term uses number_squared.
hamiltonian = tuple(tuple(-pair - density for pair, density in zip(row, density_row))
                    for row, density_row in zip(correlation, number_squared))
exact = (0, 1, 1, 0, 0, 0)
# Product of two equal-amplitude BCS factors, with both mean counts equal to one.
bcs = (1, 1, 1, 1, 0, 0)

# Four independent eigenvectors certify the full N_n = N_p = 1 spectrum.
sector_eigenpairs = (
    (-3, exact),
    (-1, (0, 1, -1, 0, 0, 0)),
    (-1, (0, 0, 0, 0, 1, 0)),
    (-1, (0, 0, 0, 0, 0, 1)),
)
for energy, vector in sector_eigenpairs:
    assert apply(number, vector) == vector
    assert apply(hamiltonian, vector) == tuple(energy * amplitude for amplitude in vector)

exact_energy = expectation(hamiltonian, exact)
bcs_energy = expectation(hamiltonian, bcs)
exact_correlation = expectation(correlation, exact)
bcs_correlation = expectation(correlation, bcs)
bcs_mean = expectation(number, bcs)
exact_variance = expectation(number_squared, exact) - expectation(number, exact) ** 2
bcs_variance = expectation(number_squared, bcs) - bcs_mean ** 2
projected = tuple(amplitude if count == 1 else 0 for amplitude, count in zip(bcs, counts))
sector_weight = Fraction(sum(amplitude ** 2 for amplitude in projected),
                         sum(amplitude ** 2 for amplitude in bcs))
assert exact_energy == bcs_energy == -3
assert bcs_mean == 1 and exact_variance == 0 and bcs_variance == Fraction(1, 2)
assert exact_correlation == 2 and bcs_correlation == Fraction(3, 2)
assert sector_weight == Fraction(1, 2) and projected == exact
print('Fixed-sector eigenvalues:', *(energy for energy, _ in sector_eigenpairs))
print('Energy, exact and BCS:', exact_energy, bcs_energy)
print('Absolute energy error:', abs(exact_energy - bcs_energy))
print('Pair correlation, exact and BCS:', exact_correlation, bcs_correlation)
print('Relative pair-correlation error:', abs(exact_correlation - bcs_correlation) / exact_correlation)
print('Particle-number variance per species, exact and BCS:', exact_variance, bcs_variance)
print('BCS probability in the target sector:', sector_weight)
