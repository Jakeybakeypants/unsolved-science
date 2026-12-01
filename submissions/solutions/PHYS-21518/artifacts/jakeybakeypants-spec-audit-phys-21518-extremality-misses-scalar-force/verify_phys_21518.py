from fractions import Fraction as Q
from math import prod

# Four-dimensional Einstein-Maxwell theory with a canonical massless scalar,
# constant gauge kinetic term, and reduced Planck mass set to one.
# For identical particles at tree level, 4*pi*r^2 times the outward force
# tends to q^2 - m^2/2 - (dm/dphi)^2 at large separation.
# The constant-scalar RN branch has q^2 = m^2/2 at extremality.

nodes = tuple(map(Q, (-2, -1, 0, 1, 2)))
nonzero_nodes = tuple(x for x in nodes if x)

def p(phi):
    return phi * prod(1 - phi / x for x in nonzero_nodes)

def mass(phi, a):
    return 1 + (1 + a * p(phi)) ** 2

phi0 = Q(0)
charge = Q(2)
# Differentiating the factored polynomial at zero leaves only the
# derivative of its leading phi factor, times the other factors at zero.
dp0 = prod(1 - phi0 / x for x in nonzero_nodes)

samples = [tuple(mass(x, a) for x in nodes) for a in (0, 1)]
assert samples[0] == samples[1] == (Q(2),) * len(nodes)
print('Exact sampled masses for both profiles:', tuple(map(str, samples[0])))

results = []
for a in (0, 1):
    m = mass(phi0, a)
    dm = 2 * (1 + a * p(phi0)) * a * dp0
    rn_margin = charge**2 - m**2 / 2
    force = rn_margin - dm**2
    results.append((rn_margin, force))
    print(f'profile={a}, mass={m}, scalar charge={dm}, RN margin={rn_margin}, outward force coefficient={force}')

assert results == [(2, 2), (2, -2)]
print('Both profiles are strictly RN-superextremal. Only profile 0 is self-repulsive.')
