from fractions import Fraction
from itertools import product
import random

# Part 1: an exact 'zero approximation' fit of asymmetric proximity data is vacuous
# without a fixed parameter budget (the problem names no model, dimension or data).
random.seed(1)
n = 6
S = [[random.randint(0, 9) for _ in range(n)] for _ in range(n)]
half = Fraction(1, 2)
D = [[(S[i][j] + S[j][i]) * half for j in range(n)] for i in range(n)]
K = [[(S[i][j] - S[j][i]) * half for j in range(n)] for i in range(n)]
exact = all(D[i][j] + K[i][j] == S[i][j] for i in range(n) for j in range(n))
sym_ok = all(D[i][j] == D[j][i] for i in range(n) for j in range(n))
skew_ok = all(K[i][j] == -K[j][i] for i in range(n) for j in range(n))
params = n * (n + 1) // 2 + n * (n - 1) // 2
print('Part 1: arbitrary asymmetric', n, 'x', n, 'matrix fitted with residual exactly 0:', exact)
print('  symmetric part ok:', sym_ok, '| skew part ok:', skew_ok)
print('  free parameters used:', params, 'vs data entries:', n * n, '(saturated, nothing is tested)')

# Part 2: acronym conflation. MDS also means Maximum Distance Separable codes.
# An exact Reed-Solomon [6,3,4] code over GF(7) satisfies the criteria's wording
# ('exact algebraic verification, zero approximation') yet is unrelated to
# asymmetric multidimensional scaling.
p = 7
k = 3
pts = [1, 2, 3, 4, 5, 6]
min_wt = 10**9
for coeffs in product(range(p), repeat=k):
    if not any(coeffs):
        continue
    word = [sum(c * pow(x, e, p) for e, c in enumerate(coeffs)) % p for x in pts]
    wt = sum(1 for v in word if v)
    min_wt = min(min_wt, wt)
singleton = len(pts) - k + 1
print('Part 2: RS code [6,3] over GF(7) min distance =', min_wt, '| Singleton bound n-k+1 =', singleton)
print('  MDS (coding-theory sense) verified exactly:', min_wt == singleton)
print('Result: an exact verifier accepts both a saturated trivial fit and an off-topic MDS code; the spec cannot tell them apart.')
