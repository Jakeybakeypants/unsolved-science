from fractions import Fraction
from math import comb

# Exact Bernoulli numbers via the standard recurrence
def bernoulli(n):
    B = [Fraction(0)] * (n + 1)
    B[0] = Fraction(1)
    for m in range(1, n + 1):
        B[m] = -sum(comb(m + 1, j) * B[j] for j in range(m)) / (m + 1)
    return B

B = bernoulli(12)

# Kervaire-Milnor: |bP_{4k}| = a_k 2^(2k-2) (2^(2k-1)-1) * numerator(B_2k / 4k), valid for k>=2
def bP4k(k):
    a = 1 if k % 2 == 0 else 2
    num = abs(B[2 * k] / (4 * k)).numerator
    return a * 2 ** (2 * k - 2) * (2 ** (2 * k - 1) - 1) * num

# Published orders |Theta_n| of the group of smooth homotopy n-spheres (Kervaire-Milnor table).
# n=4 is deliberately absent: it is the only unresolved case.
theta = {1: 1, 2: 1, 3: 1, 5: 1, 6: 1, 7: 28, 8: 2, 9: 8, 10: 6, 11: 992,
         12: 1, 13: 3, 14: 2, 15: 16256, 16: 2, 17: 16, 18: 16, 19: 523264, 20: 24}

print('Consistency check: bP_{4k} orders from the Bernoulli formula vs the published table')
for k in range(2, 6):
    n = 4 * k - 1
    bp = bP4k(k)
    assert theta[n] % bp == 0, (n, bp, theta[n])
    print(f'  dim {n}: |bP_{4*k}| = {bp}, |Theta_{n}| = {theta[n]} (divisible: OK)')

print()
print('Dimensions n<=20 where the smooth Poincare conjecture is TRUE (|Theta_n| = 1):')
true_dims = sorted(n for n, t in theta.items() if t == 1)
print(' ', true_dims)
print('Dimensions n<=20 where it is FALSE (exotic spheres exist):')
false_dims = sorted(n for n, t in theta.items() if t > 1)
print(' ', false_dims)
print('Dimensions n<=20 undecided:', [n for n in range(1, 21) if n not in theta])

# Wang-Xu 2017: Theta_61 = 0. Theta_56 = 0 is also known.
# Dimension 62: Kervaire invariant one exists (Barratt-Jones-Mahowald), so Theta_62 != 0.
# Dimension 126: Lin-Wang-Xu 2024 showed Kervaire invariant one exists, so Theta_126 != 0.
full_true = sorted(set(true_dims) | {56, 61})
print()
print('Complete known list of n with a unique smooth structure on S^n:', full_true)
print('Only unresolved dimension: n = 4 (every other n has a known answer).')
print('The catalog entry marks the whole question "open" with no definition, answer format or scope.')
print('The true-set is finite, but the false-set is cofinite and infinite, so an exact_numeric_verifier')
print('with a finite numeric payload cannot define acceptance for the full question.')
assert full_true == [1, 2, 3, 5, 6, 12, 56, 61]
