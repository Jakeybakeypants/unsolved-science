from fractions import Fraction as F
from itertools import product


def transpose(a):
    return tuple(zip(*a))


def matmul(a, b):
    return tuple(tuple(sum(x * y for x, y in zip(row, col))
                       for col in transpose(b)) for row in a)


def determinant_top(a):
    return a[0][0] * a[1][1] - a[0][1] * a[1][0]


def cell_means(m, b):
    return tuple(matmul(matmul(m, b), ((c,), (f,)))
                 for c, f in product((0, 1), repeat=2))


def cell_covariance(m):
    gram = matmul(m, transpose(m))
    return tuple(tuple(v + (i + 1 if i == j else 0)
                       for j, v in enumerate(row))
                 for i, row in enumerate(gram))


# Latent loads given randomized factors have unit covariance and Gaussian noise.
# Three continuous proxies have independent Gaussian measurement errors.
# Rows of b: intrinsic and extraneous load. Columns: complexity and format.
m_a = ((3, 1), (2, 1), (5, 2))
b_a = ((2, 1), (1, 2))
r = ((F(3, 5), F(-4, 5)), (F(4, 5), F(3, 5)))
assert matmul(r, transpose(r)) == ((1, 0), (0, 1))
m_b = matmul(m_a, transpose(r))
b_b = matmul(r, b_a)
assert all(v > 0 for m in (m_a, m_b) for row in m for v in row)
assert determinant_top(m_a) != 0 and determinant_top(m_b) != 0
assert b_a[0][0] > 0 and b_b[0][0] > 0
assert b_a[1][1] > 0 and b_b[1][1] > 0
means_a, means_b = cell_means(m_a, b_a), cell_means(m_b, b_b)
cov_a, cov_b = cell_covariance(m_a), cell_covariance(m_b)
assert means_a == means_b
assert cov_a == cov_b
assert (b_a[0][1], b_b[0][1]) == (1, -1)
print('Randomized cells checked:', len(means_a))
print('Maximum absolute proxy mean difference across cells:',
      max(abs(x[0] - y[0]) for a, b in zip(means_a, means_b) for x, y in zip(a, b)))
print('Maximum absolute proxy covariance difference:',
      max(abs(x - y) for a, b in zip(cov_a, cov_b) for x, y in zip(a, b)))
print('Format effect on intrinsic load (latent SD units):', b_a[0][1], b_b[0][1])
print('Identical full conditional Gaussian proxy laws; opposite intrinsic effects.')
