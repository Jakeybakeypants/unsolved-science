from fractions import Fraction
from math import comb

N = 7
I = range(N + 1)


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


# Unnormalized Krawtchouk basis at p = 1/2.
K = [[sum((-1)**j * choose(x, j) * choose(N - x, r - j)
          for j in range(r + 1)) for x in I] for r in I]
W = [comb(N, x) for x in I]
D = [2**N * comb(N, r) for r in I]

# Inverse times forward is the identity over the rationals.
# The separable two-dimensional transform therefore also inverts exactly.
for x in I:
    for y in I:
        entry = sum(Fraction(K[r][x] * W[y] * K[r][y], D[r]) for r in I)
        assert entry == int(x == y)


def transform(image):
    return {(r, s): sum(W[x] * W[y] * K[r][x] * K[s][y] * image[x][y]
                        for x in I for y in I) for r in I for s in I}


def mse(a, b):
    return Fraction(sum((a[x][y] - b[x][y])**2 for x in I for y in I),
                    (N + 1)**2)


a = [[127 + 127 * (-1)**(x + y) for y in I] for x in I]
b = [[127 - 127 * (-1)**(x + y) for y in I] for x in I]
midpoint = [[127 for y in I] for x in I]
ca, cb = transform(a), transform(b)
kept = [key for key in ca if sum(key) < 2*N]
assert len(kept) == 63
assert all(ca[key] == cb[key] for key in kept)
assert ca[N, N] == -cb[N, N] == 127 * 2**(2*N)
gap = mse(a, b)
assert gap == 64516
# For any shared decoded image, the mean of its two MSEs is
# its MSE to the midpoint plus one quarter of the pairwise MSE.
bound = gap / 4
assert mse(a, midpoint) == mse(b, midpoint) == bound == 16129
print('Full transform: exact inverse identity, 64 of 64 matrix entries checked')
print(f'Retained transform: {len(kept)} of {len(ca)} coefficients, all identical')
print(f'Discarded coefficient: {ca[N, N]} versus {cb[N, N]}')
print(f'Pairwise pixel MSE: {gap}')
print(f'Best possible worst-case MSE for this shared coefficient vector: {bound}')
