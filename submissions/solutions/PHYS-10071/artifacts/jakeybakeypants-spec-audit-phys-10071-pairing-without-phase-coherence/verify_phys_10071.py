from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb, exp, factorial

# Atomic attractive Hubbard model at chemical potential -U/2.
# Labels 0, 1, 2, 3 mean empty, spin up, spin down, and doubly occupied.
# Energies are in units of U/2; the Hamiltonian has no hopping terms.
energy = (0, 1, 1, 0)
sites = 5
z = Counter()
pair_trace = Counter()
transfer_trace = Counter()
for state in product(range(4), repeat=sites):
    power = sum(energy[s] for s in state)
    z[power] += 1
    if state[0] == 3:
        pair_trace[power] += 1
    if state[0] == 0 and state[1] == 3:
        moved = (3, 0) + state[2:]
        if moved == state:
            transfer_trace[power] += 1

# Exact coefficient checks with q = exp(-U/(2 k_B T)).
assert z == Counter({k: 2**sites * comb(sites, k) for k in range(sites + 1)})
assert pair_trace == Counter({k: 2**(sites - 1) * comb(sites - 1, k) for k in range(sites)})
assert not transfer_trace
break_cost = energy[1] + energy[2] - energy[3] - energy[0]
assert break_cost == 2
u_over_kb = 1200
temperature = 300
exponent = Fraction(u_over_kb, 2 * temperature)
# The omitted Taylor terms are positive: exp(2) > 7 exactly.
partial_sum = sum(exponent**k / factorial(k) for k in range(5))
assert partial_sum == 7
bound = 1 / (1 + 1 / partial_sum)
assert bound == Fraction(7, 8)

# For any N, every off-diagonal pair-transfer trace vanishes because
# transfer changes the occupation state while the Gibbs operator is diagonal.
# Site factorization gives C = I/(2*(1+q)). Its top eigenvalue is at most 1/2,
# independent of N, so this model has no pair off-diagonal long-range order.
# A boundary twist enters through phases on intersite hopping terms.
# There are none, so the free energy is constant in twist at every N and T.
print(f'Exact pair-breaking energy / k_B: {break_cost * u_over_kb // 2} K')
print(f'At {temperature} K, exact lower bound on P(empty or double): > {bound}')
print(f'P(empty or double), for illustration: {1 / (1 + exp(-float(exponent))):.6f}')
print('Exact off-diagonal pair correlations: 0 at every separation')
print('Largest pair-correlation eigenvalue: <= 1/2 for every system size')
print('Exact equilibrium phase stiffness: 0 at every temperature')
