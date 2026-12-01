from fractions import Fraction as F
import math

# FORM-20147: the statement is a generic template. It names no concrete claim about
# Volterra functional equations with vanishing delays. The criteria demand
# 'exact algebraic/numeric verification with zero approximation' (tier1_formal /
# exact_numeric_verifier), but the underlying field is asymptotic numerical
# analysis (convergence orders as h->0). A finite exact-arithmetic check of a
# convergence-order claim can pass while the claim is false.
#
# Model problem (pantograph, vanishing delay q*t): y'(t) = -y(t) + 0.5*y(q t), y(0)=1, q=1/2.
# Exact reference: power series, evaluated with exact Fractions at t=1.
q = F(1, 2)

def reference(terms=40):
    c = [F(1)]
    for k in range(terms):
        c.append((-c[k] + F(1, 2) * c[k] * q**k) / (k + 1))
    return sum(c)  # t = 1; truncation error is below 1e-40

YREF = reference()

def scheme(N):
    # backward Euler in y, lagged delay term 0.5*Y(q t_n) with linear interpolation.
    # Exact rational arithmetic, zero floating-point approximation. Order is 1.
    h = F(1, N)
    y = [F(1)]
    for n in range(N):
        if n % 2 == 0:
            d = y[n // 2]
        else:
            d = (y[n // 2] + y[n // 2 + 1]) / 2
        y.append((y[n] + F(1, 2) * h * d) / (1 + h))
    return y[-1]

rows = []
for k in range(1, 8):
    N = 2**k
    err = abs(scheme(N) - YREF)
    h = F(1, N)
    rows.append((N, err, err / h**2))

# A bogus 'theorem': |error| <= C*h^2 (order 2). The constant C is fitted on a few coarse meshes.
C = max(r[2] for r in rows[:3])
print('Bogus claim: error <= C*h^2, C fitted on N=2,4,8 -> C = %.4f' % float(C))
print('N    error(float)   err/h^2')
for N, err, rat in rows:
    ok = rat <= C
    print('%-4d %.6e  %.4f  exact-check %s' % (N, float(err), float(rat), 'PASS' if ok else 'FAIL'))

coarse_pass = all(r[2] <= C for r in rows[:3])
fine_fail = any(r[2] > C for r in rows[3:])
orders = [math.log2(float(rows[i][1] / rows[i + 1][1])) for i in range(len(rows) - 1)]
print('observed orders:', ['%.3f' % o for o in orders])
print('Exact finite-instance verifier accepts the false order-2 claim:', coarse_pass)
print('Claim refuted on finer meshes (err/h^2 grows ~1/h):', fine_fail)
assert coarse_pass and fine_fail and abs(orders[-1] - 1.0) < 0.1
print('PROOF: zero-approximation exact checks of finitely many instances cannot certify an asymptotic convergence-order claim; the tier/adapter/criteria are mismatched, and no concrete target is specified.')
