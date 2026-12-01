from fractions import Fraction


def poly_clean(p):
    return {k: v for k, v in p.items() if v != 0}


def poly_const(c):
    c_frac = Fraction(c)
    return {(0, 0): c_frac} if c_frac != 0 else {}


def poly_add(a, b):
    res = dict(a)
    for k, v in b.items():
        res[k] = res.get(k, Fraction(0)) + v
    return poly_clean(res)


def poly_sub(a, b):
    res = dict(a)
    for k, v in b.items():
        res[k] = res.get(k, Fraction(0)) - v
    return poly_clean(res)


def poly_mul(a, b):
    res = {}
    for (i1, j1), v1 in a.items():
        for (i2, j2), v2 in b.items():
            k = (i1 + i2, j1 + j2)
            res[k] = res.get(k, Fraction(0)) + v1 * v2
    return poly_clean(res)


def poly_eval(p, x0, y0):
    total = Fraction(0)
    for (i, j), c in p.items():
        total += c * (x0 ** i) * (y0 ** j)
    return total


ONE_MINUS_X2_Y2 = {(0, 0): Fraction(1), (2, 0): Fraction(-1), (0, 2): Fraction(-1)}


def sr_add(u, v):
    return (poly_add(u[0], v[0]), poly_add(u[1], v[1]))


def sr_sub(u, v):
    return (poly_sub(u[0], v[0]), poly_sub(u[1], v[1]))


def sr_mul(u, v):
    a1, b1 = u
    a2, b2 = v
    a = poly_add(poly_mul(a1, a2), poly_mul(ONE_MINUS_X2_Y2, poly_mul(b1, b2)))
    b = poly_add(poly_mul(a1, b2), poly_mul(b1, a2))
    return (a, b)


def sr_is_zero(u):
    return len(u[0]) == 0 and len(u[1]) == 0


def sr_eq(u, v):
    return sr_is_zero(sr_sub(u, v))


def sr_eval(u, x0, y0, z0):
    return poly_eval(u[0], x0, y0) + z0 * poly_eval(u[1], x0, y0)


def mat_mul_sr(A, B):
    zero = ({}, {})
    out = [[zero for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            acc = zero
            for k in range(3):
                acc = sr_add(acc, sr_mul(A[i][k], B[k][j]))
            out[i][j] = acc
    return out


def det3_sr(M):
    t0 = sr_mul(M[0][0], sr_sub(sr_mul(M[1][1], M[2][2]), sr_mul(M[1][2], M[2][1])))
    t1 = sr_mul(M[0][1], sr_sub(sr_mul(M[1][0], M[2][2]), sr_mul(M[1][2], M[2][0])))
    t2 = sr_mul(M[0][2], sr_sub(sr_mul(M[1][0], M[2][1]), sr_mul(M[1][1], M[2][0])))
    return sr_add(sr_sub(t0, t1), t2)


def mat_mul_num(A, B):
    out = [[Fraction(0) for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            out[i][j] = sum(A[i][k] * B[k][j] for k in range(3))
    return out


def det3_num(M):
    return (
        M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
        - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
        + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])
    )


def inv3_num(M):
    d = det3_num(M)
    assert d != 0
    adj = [[Fraction(0) for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            r0, r1 = [r for r in range(3) if r != i]
            c0, c1 = [c for c in range(3) if c != j]
            minor = M[r0][c0] * M[r1][c1] - M[r0][c1] * M[r1][c0]
            sign = 1 if (i + j) % 2 == 0 else -1
            adj[j][i] = (sign * minor) / d
    return adj


def main():
    zero = ({}, {})
    one = (poly_const(1), {})
    x = ({(1, 0): Fraction(1)}, {})
    y = ({(0, 1): Fraction(1)}, {})
    z = ({}, poly_const(1))
    v = [x, y, z]

    E = [[zero for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            diag = one if i == j else zero
            E[i][j] = sr_sub(diag, sr_mul(v[i], v[j]))

    E2 = mat_mul_sr(E, E)
    for i in range(3):
        for j in range(3):
            assert sr_eq(E2[i][j], E[i][j])

    trE = sr_add(sr_add(E[0][0], E[1][1]), E[2][2])
    assert sr_eq(trE, (poly_const(2), {}))

    D = [[one, zero, zero], [zero, one, zero], [zero, zero, zero]]

    Px = [[E[i][1], E[i][2], v[i]] for i in range(3)]
    Py = [[E[i][2], E[i][0], v[i]] for i in range(3)]
    Pz = [[E[i][0], E[i][1], v[i]] for i in range(3)]

    assert sr_eq(det3_sr(Px), x)
    assert sr_eq(det3_sr(Py), y)
    assert sr_eq(det3_sr(Pz), z)

    for P_sym in (Px, Py, Pz):
        EP = mat_mul_sr(E, P_sym)
        PD = mat_mul_sr(P_sym, D)
        for i in range(3):
            for j in range(3):
                assert sr_eq(EP[i][j], PD[i][j])

    D_num = [
        [Fraction(1), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0)],
    ]

    tested = 0
    passed_exact_diag = 0
    for u_int in (-2, -1, 0, 1, 2):
        for w_int in (-2, -1, 0, 1, 2):
            denom = Fraction(1 + u_int * u_int + w_int * w_int)
            x0 = Fraction(2 * u_int) / denom
            y0 = Fraction(2 * w_int) / denom
            z0 = Fraction(u_int * u_int + w_int * w_int - 1) / denom
            assert x0 * x0 + y0 * y0 + z0 * z0 == 1

            E_num = [[sr_eval(E[i][j], x0, y0, z0) for j in range(3)] for i in range(3)]
            assert mat_mul_num(E_num, E_num) == E_num
            assert E_num[0][0] + E_num[1][1] + E_num[2][2] == 2

            choices = [(abs(x0), Px), (abs(y0), Py), (abs(z0), Pz)]
            _, best_P = max(choices, key=lambda item: item[0])
            P_num = [[sr_eval(best_P[i][j], x0, y0, z0) for j in range(3)] for i in range(3)]
            P_inv = inv3_num(P_num)
            sim = mat_mul_num(mat_mul_num(P_inv, E_num), P_num)
            assert sim == D_num

            tested += 1
            passed_exact_diag += 1

    print("FORM-21890 Spec Audit Quantitative Repro")
    print("Ring R_Q = Q[x,y,z]/(x^2+y^2+z^2-1) is a UFD (by Nagata's criterion at 1-z), hence a GCD domain.")
    print("Symbolic matrix E = I_3 - v*v^T over R_Q:")
    print("  E^2 == E identically in M_3(R_Q): True (zero approximation)")
    print("  tr(E) == 2 identically in R_Q: True")
    print("  det(Px)=x, det(Py)=y, det(Pz)=z and E*P_k == P_k*diag(1,1,0) identically: True")
    print(f"Exact rational fiber checks on S^2(Q): {passed_exact_diag}/{tested} points pass exact_numeric_verifier (100%)")
    print("Global algebraic obstruction: im(E) is the algebraic tangent bundle of S^2 (non-free by Hairy Ball Theorem),")
    print("so E is NOT similar to diag(1,1,0) over R_Q (or R_R) despite passing 100% of exact rational/localized checks.")
    print("Conclusion: exact_numeric_verifier cannot validate universal GCD-domain theorems claimed under tier1_formal.")


if __name__ == "__main__":
    main()
