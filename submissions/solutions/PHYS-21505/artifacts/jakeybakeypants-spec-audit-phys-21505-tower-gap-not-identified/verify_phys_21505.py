from fractions import Fraction as F


def background(u, h):
    # Reduced Planck units. u = exp(-phi) gives alpha = 2/3.
    # Hamilton-Jacobi solution: H = h*(1-u), dH/dphi = h*u.
    H = h * (1 - u)
    H_phi = h * u
    kinetic = 2 * H_phi**2
    potential = 3 * H**2 - kinetic
    epsilon = kinetic / H**2
    assert kinetic + potential == 3 * H**2
    return H, potential, epsilon


def gap(u, u_ref, rate):
    # Unit reference gap for both towers; m_n = n * gap.
    # For u <= u_ref this is exp(-rate * field_distance).
    return (u / u_ref)**rate


u_ref = F(1, 4)
u_star = F(1, 256)
h = F(1, 1024)
H, V, epsilon = background(u_star, h)
assert H == F(255, 262144)
assert V > 0 and epsilon == F(2, 65025) < 1
assert background(u_ref, h)[2] < 1
for rate in (1, 2):
    assert gap(u_ref, u_ref, rate) == 1

lightest_a = gap(u_star, u_ref, 1)
lightest_b = gap(u_star, u_ref, 2)
assert lightest_a == F(1, 64)
assert lightest_b == F(1, 4096)
assert H / lightest_a == F(255, 4096) < 1
assert H / lightest_b == F(255, 64) > 1
assert 3 * lightest_b < H < 4 * lightest_b

print(f'Common alpha=2/3 background: H={H}, V={V}, epsilon_H={epsilon}')
print('Both towers have unit lightest mass at the same reference field.')
print(f'Rate 1: gap={lightest_a}, H/gap={H / lightest_a}; gap > H.')
print(f'Rate 2: gap={lightest_b}, H/gap={H / lightest_b}; three tower levels below H.')
print('Exact counterexample: the same verified inflationary background does not determine tower decoupling.')
