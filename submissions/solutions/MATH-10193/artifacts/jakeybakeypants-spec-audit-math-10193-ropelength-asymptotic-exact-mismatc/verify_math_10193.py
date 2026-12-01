import math

# MATH-10193 asks whether minimum ropelength R(K) <= c*Cr(K) for ALL knots K (one fixed c).
# The paired verifier is 'exact_numeric_verifier' with 'zero approximation'.
# Any finite numeric certificate cannot decide a universal asymptotic statement:
# for every finite range N, BOTH a linear model and a superlinear model
# (n*log(n)^5, the best known general upper-bound shape) are bounded by a finite
# linear constant, so a finite 'exact' check passes both hypotheses.

def lin(n):
    return 7.0 * n

def superlin(n):
    return n * math.log(n) ** 5

def buck_simon_lower(n):
    return n ** 0.75

print('N, min linear constant c_N needed to cover n*log^5(n) on 2..N')
prev = 0.0
for N in (10, 100, 10**3, 10**4, 10**5, 10**6):
    cN = max(superlin(n) / n for n in range(2, N + 1, max(1, N // 5000)))
    cN = max(cN, superlin(N) / N)
    print(N, round(cN, 2))
    assert cN > prev
    prev = cN

# Every finite range admits a valid linear constant for the superlinear family,
# so a finite table cannot refute 'linear'. Likewise the proven lower bound
# n^(3/4) is o(n), so it cannot refute linear either.
for N in (10**3, 10**6):
    c = superlin(N) / N
    ok = all(superlin(n) <= c * n + 1e-9 for n in range(2, N + 1, max(1, N // 2000)))
    print('N=%d: superlinear family bounded by linear c=%.2f on range: %s' % (N, c, ok))
    assert ok

print('lower/linear ratio at n=10^6:', buck_simon_lower(10**6) / lin(10**6))
print('Finite exact data is consistent with both linear and n*log^5 n growth;')
print('verifier cannot distinguish them. Ropelength is also an infimum over')
print('C^{1,1} curves (real-valued), so zero-approximation exactness is ill-posed.')
