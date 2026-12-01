import math
from fractions import Fraction

# FORM-20319: Marcinkiewicz-Zygmund (MZ) inequalities for exponential weights.
# Pure-stdlib repro (no numpy needed).
#
# Claim audited: the catalog entry states no concrete theorem, yet the verifier
# (tier1_formal / exact_numeric_verifier) accepts 'exact numeric verification with
# zero approximation'. An MZ inequality is a statement UNIFORM in the degree n:
#   A * int |P W|^2 <= sum_j lambda_j |P(x_j)|^2 <= B * int |P W|^2  for all deg P <= m.
# Any finite exact check passes with A=B=1 while the uniform statement fails.
# Weight: W^2 = exp(-x^2) (Hermite/Freud), p=2.

PI = math.pi

def hvals(N, x):
    # orthonormal Hermite polynomials h_0..h_N for weight exp(-x^2)
    h = [PI ** -0.25]
    if N >= 1:
        h.append(math.sqrt(2.0) * x * h[0])
    for k in range(1, N):
        h.append(math.sqrt(2.0 / (k + 1)) * x * h[k] - math.sqrt(k / (k + 1.0)) * h[k - 1])
    return h

def roots_hN(N):
    R = math.sqrt(2.0 * N + 1.0) + 1.0
    M = 20001
    xs = [-R + 2.0 * R * i / M for i in range(M + 1)]
    fs = [hvals(N, x)[N] for x in xs]
    out = []
    for i in range(M):
        a, b, fa, fb = xs[i], xs[i + 1], fs[i], fs[i + 1]
        if fa == 0.0:
            out.append(a)
        elif fa * fb < 0:
            for _ in range(80):
                c = 0.5 * (a + b)
                fc = hvals(N, c)[N]
                if fa * fc <= 0:
                    b, fb = c, fc
                else:
                    a, fa = c, fc
            out.append(0.5 * (a + b))
    return out

def cont_norm_sq(k):
    # trapezoid rule (spectrally accurate here) for int h_k(x)^2 exp(-x^2) dx
    L, M = 14.0, 5600
    hh = 2 * L / M
    s = 0.0
    for i in range(M + 1):
        x = -L + i * hh
        s += hvals(k, x)[k] ** 2 * math.exp(-x * x)
    return s * hh

print('=== Part 1: finite check certifies MZ with A=B=1, uniform claim fails at degree N ===')
print(' N | max|ratio-1| over deg<=N-1 | ratio at deg N (P=h_N) | continuous norm of h_N')
worst_pass = 0.0
fail_ratios = []
for N in range(2, 9):
    xs = roots_hN(N)
    assert len(xs) == N, (N, len(xs))
    lam = []
    for x in xs:
        hv = hvals(N, x)
        lam.append(1.0 / sum(hv[k] ** 2 for k in range(N)))  # Christoffel numbers
    dev = 0.0
    for k in range(N):
        disc = sum(l * hvals(N, x)[k] ** 2 for l, x in zip(lam, xs))
        dev = max(dev, abs(disc - 1.0))
    discN = sum(l * hvals(N, x)[N] ** 2 for l, x in zip(lam, xs))
    cn = cont_norm_sq(N)
    worst_pass = max(worst_pass, dev)
    fail_ratios.append(discN / cn)
    print(' %d | %.3e | %.3e | %.6f' % (N, dev, discN / cn, cn))

print('Max deviation from exact equality on all tested degrees < N:', '%.3e' % worst_pass)
print('Ratio (discrete/continuous) at degree N, i.e. lower MZ constant A:', ['%.1e' % r for r in fail_ratios])
assert worst_pass < 1e-9          # finite check 'passes' with constant 1
assert max(fail_ratios) < 1e-12   # lower MZ inequality is false (A=0) one degree up

print()
print('=== Part 2: exact rational certificate that is true but irrelevant to the open problem ===')
# 3-point Gauss-Hermite for exp(-x^2): nodes 0, +-sqrt(3/2); weights/sqrt(pi) = 2/3, 1/6, 1/6.
# Moments/sqrt(pi) of x^(2k) are (2k-1)!!/2^k.  Exact Fraction arithmetic, zero approximation.
def dfact(n):
    r = 1
    while n > 1:
        r *= n
        n -= 2
    return r

all_ok = True
for k in range(0, 3):
    quad = Fraction(2, 3) * (1 if k == 0 else 0) + 2 * Fraction(1, 6) * Fraction(3, 2) ** k
    exact = Fraction(dfact(2 * k - 1), 2 ** k)
    print(' degree %d: quad=%s exact=%s equal=%s' % (2 * k, quad, exact, quad == exact))
    all_ok = all_ok and (quad == exact)
quad3 = 2 * Fraction(1, 6) * Fraction(3, 2) ** 3
exact3 = Fraction(dfact(5), 8)
print(' degree 6: quad=%s exact=%s equal=%s' % (quad3, exact3, quad3 == exact3))
assert all_ok and quad3 != exact3
print('An exact, zero-approximation, fully reproducible identity (valid only for fixed n=3, degree<=5)')
print('satisfies the stated criterion text, yet says nothing about uniform-in-n MZ constants,')
print('exponential-weight classes, or singular-integral (Hilbert transform) convergence.')
print()
print('RESULT: the criterion cannot distinguish a finite exact identity from the open problem;')
print('quantifier order (for all n, constants independent of n) and the weight class are unspecified.')
