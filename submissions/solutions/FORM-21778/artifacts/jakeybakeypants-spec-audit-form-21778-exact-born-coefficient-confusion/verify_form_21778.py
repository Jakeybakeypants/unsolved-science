from fractions import Fraction as Q
from math import comb

# Repulsive potential V = 128 when all three pair displacements
# have infinity norm at most 1, and zero otherwise.
# In each coordinate the relative support is a square of area 4
# minus two right triangles of area 1/2 each.
area = Q(4) - 2 * Q(1, 2)
B = 128 * area**3

# The constant N-body state on a periodic cube has zero kinetic
# energy and exact interaction expectation B * comb(N, 3) / L**6.
# Divide by volume and density cubed along N = n**3, L = n**2.
n = 10
N, L = n**3, n**2
rho = Q(N, L**3)
trial_energy = B * comb(N, 3) / L**6
trial_coefficient = trial_energy / L**3 / rho**3
assert trial_coefficient == B * Q(comb(N, 3), N**3)
born_coefficient = B / 6

# Relative coordinates are x = r1-r2 and y = r1-r3. The kinetic
# form is 2 times the integral of |grad_x w|^2 + |grad_y w|^2
# + grad_x w dot grad_y w. Take w = t * phi, with phi a product
# of six copies of g, which is 1 on [-1,1], linear on the two ramp
# intervals, and 0 outside [-2,2]. Then phi = 1 on the support
# of V. Cross terms vanish because the integral of g*g' is zero.
g_square = 2 + 2 * Q(1, 3)
g_prime_square = Q(2)
K = 2 * 6 * g_prime_square * g_square**5
t = B / (B + K)
scattering_upper = K * t**2 + B * (1 - t)**2
assert scattering_upper == B * K / (B + K)
true_coefficient_upper = scattering_upper / 6
assert 0 < true_coefficient_upper < trial_coefficient < born_coefficient
assert 2 * true_coefficient_upper < born_coefficient

print('Density on the example periodic cube:', rho)
print('Exact constant-state coefficient at this N:', trial_coefficient)
print('Constant-state coefficient as N tends to infinity:', born_coefficient)
print('Rigorous upper bound on the scattering-law coefficient:', true_coefficient_upper)
print('Exact lower bound on the coefficient gap:', born_coefficient - true_coefficient_upper)
print('The scattering-law coefficient is strictly less than half the exact constant-state limit.')