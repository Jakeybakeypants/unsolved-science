from fractions import Fraction as F
from math import comb, factorial

N = 20

def denominator(k, altered):
    # The added term is a polynomial in k and vanishes at k = 2 through N.
    return k + 1 + (2 * comb(k - 2, N - 1)**2 if altered else 0)

def propagate(depth, tail, altered):
    x = F(tail)
    for k in range(depth - 1, 1, -1):
        x = denominator(k, altered) - F(k) / x
    return 1 + 1 / (1 - 1 / x)

def convergent(depth, altered):
    if depth == 1:
        return F(2)
    return propagate(depth, denominator(depth, altered), altered)

def limit_bounds(depth, altered):
    # Each deeper finite tail at k lies in [a(k)-1, a(k)].
    # The backward maps preserve these bounds and contract by at most k/(k+1)^2.
    a = denominator(depth, altered)
    ends = [propagate(depth, t, altered) for t in (a - 1, a)]
    return min(ends), max(ends)

# For the original fraction, the continuant denominator is n!:
# Q_n = (n+1) Q_(n-1) - (n-1) Q_(n-2), with Q_0 = Q_1 = 1.
# The continuant determinant gives P_n/Q_n - P_(n-1)/Q_(n-1) = 1/n!.
# Thus the original convergents are the factorial partial sums for e.
partial = F(1)
for n in range(1, N + 1):
    partial += F(1, factorial(n))
    assert convergent(n, False) == convergent(n, True) == partial

true_lo, true_hi = limit_bounds(N + 1, False)
false_lo, false_hi = limit_bounds(N + 1, True)
gap = true_lo - false_hi
assert false_lo <= false_hi < true_lo <= true_hi
print(f'Exact convergent checks passed by both fractions: {N}/{N}')
print(f'First differing denominator: depth {N + 1}, values {denominator(N + 1, False)} and {denominator(N + 1, True)}')
print(f'e enclosure: [{true_lo}, {true_hi}]')
print(f'Altered limit enclosure: [{false_lo}, {false_hi}]')
print(f'Certified positive separation: {gap} (about {float(gap):.3e})')