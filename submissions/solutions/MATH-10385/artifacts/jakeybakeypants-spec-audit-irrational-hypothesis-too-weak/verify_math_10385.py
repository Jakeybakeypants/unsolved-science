import math
from fractions import Fraction

# Literal catalog statement: 'transcendence of at least one of four exponentials of
# combinations of irrationals'. The real conjecture needs x1,x2 Q-linearly independent
# AND y1,y2 Q-linearly independent. 'Irrational' alone is far too weak.
#
# Counterexample to the literal reading:
#   x1 = sqrt2,          x2 = 2*sqrt2            (both irrational, Q-dependent)
#   y1 = ln2/sqrt2,      y2 = 2*ln2/sqrt2        (both irrational, Q-dependent)
# Then x_i*y_j = a_i*b_j*ln2 with a=(1,2), b=(1,2) exact rationals,
# so exp(x_i*y_j) = 2**(a_i*b_j), an integer, hence algebraic.

a = [Fraction(1), Fraction(2)]   # x_i = a_i * sqrt(2)
b = [Fraction(1), Fraction(2)]   # y_j = b_j * ln2 / sqrt(2)

print('Exact (Fraction) exponents k_ij with exp(x_i*y_j) = 2**k_ij:')
all_alg = True
for i in range(2):
    for j in range(2):
        k = a[i] * b[j]
        is_int = (k.denominator == 1)
        all_alg &= is_int
        print(f'  i={i+1} j={j+1}: k={k}  -> exp = 2**{k} = {2**int(k)}  algebraic(integer)={is_int}')
print('ALL FOUR EXPONENTIALS ALGEBRAIC (exact):', all_alg)

# Float sanity check of the actual real numbers
x = [a[0] * math.sqrt(2), a[1] * math.sqrt(2)]
y = [float(b[0]) * math.log(2) / math.sqrt(2), float(b[1]) * math.log(2) / math.sqrt(2)]
maxerr = 0.0
for i in range(2):
    for j in range(2):
        v = math.exp(x[i] * y[j])
        target = 2 ** int(a[i] * b[j])
        maxerr = max(maxerr, abs(v - target) / target)
        print(f'  float exp(x{i+1}*y{j+1}) = {v:.12f}  (integer {target})')
print('max relative float error:', maxerr)

# Irrationality of the inputs
# sqrt2: rational root theorem -> t^2-2 has no rational root (only candidates +-1,+-2)
cands = [Fraction(s * n) for n in (1, 2) for s in (1, -1)]
print('sqrt2 irrational (no rational root of t^2-2):', all(c * c != 2 for c in cands))
# y1 = ln2/sqrt2: if rational q then ln2 = q*sqrt2 is algebraic; but then
# e^(ln2) = 2 would be transcendental by Lindemann-Weierstrass (e^alpha, alpha nonzero algebraic),
# a contradiction. So y1, y2 are irrational (indeed transcendental).
print('y1,y2 irrational by Lindemann-Weierstrass (ln2 is transcendental).')

# Linear dependence over Q (the missing hypothesis): x2 = 2*x1 and y2 = 2*y1
print('Q-dependence: 2*x1 - x2 =', 2 * x[0] - x[1], '; 2*y1 - y2 =', 2 * y[0] - y[1])

assert all_alg and maxerr < 1e-12
print('RESULT: literal spec ("combinations of irrationals") is FALSE; only the')
print('Q-linear-independence hypothesis (absent from the spec) makes it the open conjecture.')
