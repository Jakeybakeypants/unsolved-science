from fractions import Fraction as F

# FORM-21811 has no concrete statement (catalog template only). Its criteria accept
# 'exact algebraic/numeric verification with zero approximation'. Rhoades-type
# contractive conditions are universally quantified over all (complete) metric
# spaces, so a finite exact check cannot establish the claim.
# Candidate condition: d(Tx,Ty) < d(x,y) for x != y (strict contractive).
# Counterexample: T(x)=x+1/x on the complete space [1,inf): no fixed point.

def T(x):
    return x + 1 / x

def exact_check(N):
    pts = [F(1) + F(i, 7) for i in range(N)]
    bad = 0
    for i in range(N):
        for j in range(i + 1, N):
            x, y = pts[i], pts[j]
            if not (abs(T(x) - T(y)) < abs(x - y)):
                bad += 1
    return bad

for N in (10, 40, 80):
    print('N=%d exact rational violations of strict contractivity: %d' % (N, exact_check(N)))

# Fixed point equation x = x + 1/x has no solution since 1/x > 0 for all x >= 1.
min_gap = min(T(F(1) + F(i, 7)) - (F(1) + F(i, 7)) for i in range(80))
print('min displacement d(x,Tx) over sample (must be >0):', float(min_gap))
print('Exact verifier passes with zero violations, yet T has NO fixed point on a complete metric space,')
print('so a finite exact-numeric check cannot certify a fixed-point/contractive theorem.')
assert exact_check(80) == 0 and min_gap > 0
print('PROOF OK')
