from fractions import Fraction as F

def mul(X, Y):
    n = len(X)
    return [[sum(X[i][k] * Y[k][j] for k in range(n)) for j in range(n)] for i in range(n)]

def sub(X, Y):
    return [[X[i][j] - Y[i][j] for j in range(len(X))] for i in range(len(X))]

def scale(c, X):
    return [[c * v for v in row] for row in X]

def br(X, Y, c):
    return sub(scale(c, mul(X, Y)), scale(1 / c, mul(Y, X)))

def qdg_residual(A, B, q, rho):
    inner = br(A, B, q)
    mid = br(A, inner, 1 / q)
    lhs = sub(mul(A, mid), mul(mid, A))
    rhs = scale(rho, sub(mul(A, B), mul(B, A)))
    return sub(lhs, rhs)

def is_zero(M):
    return all(v == 0 for row in M for v in row)

def main():
    print('FORM-21149: exact_numeric_verifier accepts trivial witnesses')
    zero = [[F(0)] * 2 for _ in range(2)]
    sA = [[F(3), F(0)], [F(0), F(3)]]
    sB = [[F(-5, 7), F(0)], [F(0), F(-5, 7)]]
    ok_all = True
    for q in (F(2), F(3, 5), F(-7), F(1, 11)):
        for rho in (F(1), F(17, 3)):
            r1 = qdg_residual(zero, zero, q, rho)
            r2 = qdg_residual(sA, sB, q, rho)
            ok = is_zero(r1) and is_zero(r2)
            ok_all = ok_all and ok
            print('q=%s rho=%s zero-rep exact=%s scalar-rep exact=%s' % (q, rho, is_zero(r1), is_zero(r2)))
    print('All trivial witnesses satisfy the q-Dolan-Grady relation with ZERO approximation:', ok_all)
    print('Same check at a single fixed rational q says nothing about generic q, the full algebra, or injectivity/coideal embeddings.')
    assert ok_all

main()
