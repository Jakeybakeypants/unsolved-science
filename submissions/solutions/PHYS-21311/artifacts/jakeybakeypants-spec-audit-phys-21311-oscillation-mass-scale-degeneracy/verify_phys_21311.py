from fractions import Fraction as F
from itertools import product


def matmul(a, b):
    return tuple(tuple(sum(x * y for x, y in zip(row, col))
                       for col in zip(*b)) for row in a)


c12, s12 = F(4, 5), F(3, 5)
c13, s13 = F(195, 197), F(28, 197)
c23, s23 = F(3, 5), F(4, 5)
r12 = ((c12, s12, 0), (-s12, c12, 0), (0, 0, 1))
r13 = ((c13, 0, s13), (0, 1, 0), (-s13, 0, c13))
r23 = ((1, 0, 0), (0, c23, s23), (0, -s23, c23))
u = matmul(matmul(r23, r13), r12)
assert matmul(u, tuple(zip(*u))) == ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def probability_signatures(m2):
    # A signature maps each signed frequency to its exact coefficient
    # in the vacuum probability as a function of x = L / (2E).
    result = {}
    for a, b in product(range(3), repeat=2):
        coeff = {}
        for i, j in product(range(3), repeat=2):
            w = m2[i] - m2[j]
            coeff[w] = coeff.get(w, 0) + u[a][i] * u[b][i] * u[a][j] * u[b][j]
        result[a, b] = {w: v for w, v in coeff.items() if v}
    return result


def beta_mass_squared(m2):
    return sum(weight**2 * mass2 for weight, mass2 in zip(u[0], m2))


spectrum_a = (F(0), F(3, 40000), F(1, 400))
shift = F(1, 2500)
spectrum_b = tuple(m2 + shift for m2 in spectrum_a)
a = probability_signatures(spectrum_a)
b = probability_signatures(spectrum_b)
assert len(a) == 9 and a == b
assert sum(w != 0 for w in a[0, 0]) == 6
beta_gap = beta_mass_squared(spectrum_b) - beta_mass_squared(spectrum_a)
assert beta_gap == shift
print('Matched vacuum flavor probabilities: 9 of 9, exactly, for every L/E')
print('Electron survival channel: 6 nonzero-frequency terms, all matched exactly')
print('Lightest mass squared: A =', min(spectrum_a), 'B =', min(spectrum_b), 'eV^2')
print('Difference in effective beta-decay mass squared:', beta_gap, 'eV^2')
print('Identical oscillation observables do not identify the absolute mass scale.')
