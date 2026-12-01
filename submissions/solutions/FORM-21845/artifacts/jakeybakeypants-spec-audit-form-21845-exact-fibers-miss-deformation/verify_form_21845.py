from fractions import Fraction
from math import factorial, prod

N = 16
ORDER = 3
PROBES = range(N)
DEN = factorial(N) ** (ORDER + 1)

# The Legendre parameter is 2 plus a normalized polynomial vanishing
# to order four at each probe. The reference family has parameter 2.
def parameter(s):
    return 2 + Fraction(prod(s - a for a in PROBES) ** (ORDER + 1), DEN)


def parameter_jet(s):
    coeffs = [1] + [0] * ORDER
    for a in PROBES:
        for _ in range(ORDER + 1):
            coeffs = [(s - a) * c + (coeffs[k - 1] if k else 0)
                      for k, c in enumerate(coeffs)]
    result = [Fraction(c, DEN) for c in coeffs]
    result[0] += 2
    return result


def discriminant(t):
    return 16 * t * t * (1 - t) ** 2


def j_invariant(t):
    assert discriminant(t) != 0
    return Fraction(256) * (1 - t + t * t) ** 3 / (t * t * (1 - t) ** 2)


reference_jet = [Fraction(2)] + [Fraction(0)] * ORDER
reference_j = j_invariant(Fraction(2))
for s in PROBES:
    assert parameter_jet(s) == reference_jet
    assert j_invariant(parameter(s)) == reference_j

heldout = parameter(N)
heldout_j = j_invariant(heldout)
assert heldout == 3
assert reference_j == 1728 and heldout_j == Fraction(21952, 9)
assert heldout_j != reference_j
print(f'{N} exact probe fibers agree; {N * (ORDER + 1)} exact Taylor coefficients agree through order {ORDER}.')
print(f'At the untested parameter s={N}, the discriminant is {discriminant(heldout)} and j={heldout_j}, versus reference j={reference_j}.')
print('The held-out smooth compactification is not isomorphic to the reference, so exact probe agreement does not establish isotriviality.')