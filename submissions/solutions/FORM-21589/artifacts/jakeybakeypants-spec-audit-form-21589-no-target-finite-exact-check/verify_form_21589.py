from fractions import Fraction

# FORM-21589: multiple Fourier series convergence. The spec names no concrete theorem,
# yet demands exact verification with zero approximation (tier1_formal / exact_numeric_verifier).
# Convergence is a limit statement, and the summation order for multiple series is unspecified.

def coeff(m, n):
    # double-indexed coefficient array, m,n >= 1
    if n == m:
        return Fraction(1)
    if n == m + 1:
        return Fraction(-1)
    return Fraction(0)

def square_sum(N):
    return sum(coeff(m, n) for m in range(1, N + 1) for n in range(1, N + 1))

def rows_then_cols(N, M):
    return sum(sum(coeff(m, n) for n in range(1, M + 1)) for m in range(1, N + 1))

def cols_then_rows(N, M):
    return sum(sum(coeff(m, n) for m in range(1, N + 1)) for n in range(1, M + 1))

print('PART 1: summation-order ambiguity (all arithmetic exact, Fractions)')
for N in (10, 50, 200):
    sq = square_sum(N)
    r = rows_then_cols(N, 10 * N)
    c = cols_then_rows(10 * N, N)
    print('N=%d square=%s  iterated(rows inner, M=10N)=%s  iterated(cols inner)=%s' % (N, sq, r, c))
assert square_sum(200) == 1
assert rows_then_cols(200, 2000) == 0
assert cols_then_rows(2000, 200) == 1
print('Same coefficients: square limit 1, row-first iterated limit 0.')
print('The spec never fixes the partial-sum scheme, so an exact check is not well defined.')

print()
print('PART 2: finite exact checks cannot separate convergent from divergent data')
K = 1000
f = {(m, n): Fraction(1, 2 ** (m + n)) for m in range(1, 8) for n in range(1, 8)}
g = dict(f)
g[(K, K)] = Fraction(1)  # perturbation far beyond any finite check range

def partial(d, N):
    return sum(v for (m, n), v in d.items() if max(m, n) <= N)

for N in (10, 100, 500):
    assert partial(f, N) == partial(g, N)
    print('N=%d: exact partial sums identical: %s' % (N, partial(f, N)))
print('Any exact finite check up to N<%d accepts both; true limits differ by 1.' % K)
print('A zero-approximation verifier has no finite certificate to check without a stated theorem.')
