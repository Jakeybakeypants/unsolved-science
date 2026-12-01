from fractions import Fraction as F


def verify_density_matrix(rho):
    assert sum(rho[i][i] for i in range(4)) == 1
    assert all(rho[i][j] == rho[j][i] for i in range(4) for j in range(4))
    # Both examples have support on the span of |00> and |11>.
    assert all(rho[i][j] == 0 for i in range(4) for j in range(4)
               if i in (1, 2) or j in (1, 2))
    assert rho[0][0] >= 0 and rho[3][3] >= 0
    assert rho[0][0] * rho[3][3] >= rho[0][3] ** 2


def observables(rho):
    probabilities = tuple(rho[i][i] for i in range(4))
    marginal_a = tuple(tuple(sum(rho[2*a+b][2*c+b] for b in range(2))
                             for c in range(2)) for a in range(2))
    marginal_b = tuple(tuple(sum(rho[2*a+b][2*a+d] for a in range(2))
                             for d in range(2)) for b in range(2))
    xx = sum(rho[i][3-i] for i in range(4))
    bell_fidelity = (rho[0][0] + rho[0][3] + rho[3][0] + rho[3][3]) / 2
    return probabilities, marginal_a, marginal_b, xx, bell_fidelity


half = F(1, 2)
zero = F(0)
bell = tuple(tuple(half if i in (0, 3) and j in (0, 3) else zero
                   for j in range(4)) for i in range(4))
mixture = tuple(tuple(half if i == j and i in (0, 3) else zero
                      for j in range(4)) for i in range(4))
verify_density_matrix(bell)
verify_density_matrix(mixture)
bell_obs = observables(bell)
mixture_obs = observables(mixture)
assert bell_obs[:3] == mixture_obs[:3]
assert bell_obs[3:] == (1, 1)
assert mixture_obs[3:] == (0, half)
print('Both states have exact Z-basis probabilities:', ', '.join(map(str, bell_obs[0])))
print('Both states have identical single-qubit density matrices, I/2.')
print('X tensor X expectation, Bell versus separable mixture:', bell_obs[3], mixture_obs[3])
print('Bell fidelity, Bell versus separable mixture:', bell_obs[4], mixture_obs[4])
print('The Bell state exceeds the separable fidelity bound of 1/2. The mixture is explicitly separable.')
