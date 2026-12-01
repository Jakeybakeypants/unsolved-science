from fractions import Fraction


def zeros(n, m):
    return [[Fraction(0) for _ in range(m)] for _ in range(n)]


def eye(n):
    mat = zeros(n, n)
    for i in range(n):
        mat[i][i] = Fraction(1)
    return mat


def diag(vals):
    n = len(vals)
    mat = zeros(n, n)
    for i, v in enumerate(vals):
        mat[i][i] = Fraction(v)
    return mat


def transpose(a):
    return [[a[r][c] for r in range(len(a))] for c in range(len(a[0]))]


def matmul(a, b):
    rows, inner, cols = len(a), len(b), len(b[0])
    out = zeros(rows, cols)
    for i in range(rows):
        for k in range(inner):
            aik = a[i][k]
            if aik == 0:
                continue
            for j in range(cols):
                out[i][j] += aik * b[k][j]
    return out


def scale_mat(a, s):
    return [[v * s for v in row] for row in a]


def mat_add(a, b):
    return [[a[i][j] + b[i][j] for j in range(len(a[0]))] for i in range(len(a))]


def trace(a):
    return sum((a[i][i] for i in range(len(a))), Fraction(0))


def kron(a, b):
    ra, ca = len(a), len(a[0])
    rb, cb = len(b), len(b[0])
    out = zeros(ra * rb, ca * cb)
    for i in range(ra):
        for j in range(ca):
            aij = a[i][j]
            if aij == 0:
                continue
            for p in range(rb):
                for q in range(cb):
                    out[i * rb + p][j * cb + q] = aij * b[p][q]
    return out


def charpoly_one_minus_x_a(a):
    """Exact coefficients of det(I_n - X * A) = sum_{k=0}^n c_k X^k via Faddeev-LeVerrier."""
    n = len(a)
    ident = eye(n)
    coeffs = [Fraction(1)]
    b_prev = ident
    for k in range(1, n + 1):
        c_k = matmul(a, b_prev)
        a_k = -trace(c_k) / Fraction(k)
        coeffs.append(a_k)
        b_prev = mat_add(c_k, scale_mat(ident, a_k))
    return coeffs


def main():
    spec_statement = (
        "Peer-reviewed open frontier (2011, 185 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    )
    required_terms = [
        "local field",
        "dual group",
        "weil",
        "l-packet",
        "gamma",
        "central character",
    ]
    found_terms = [t for t in required_terms if t in spec_statement.lower()]

    j_symp = [
        [Fraction(0), Fraction(0), Fraction(1), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(1)],
        [Fraction(-1), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(-1), Fraction(0), Fraction(0)],
    ]
    m1 = diag([1, -1, 2, -2])
    m2 = diag([1, -1, -2, 2])

    lhs1 = matmul(matmul(transpose(m1), j_symp), m1)
    lhs2 = matmul(matmul(transpose(m2), j_symp), m2)
    assert lhs1 == scale_mat(j_symp, Fraction(2))
    assert lhs2 == scale_mat(j_symp, Fraction(-2))

    perm_s = [
        [Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(1)],
        [Fraction(0), Fraction(0), Fraction(1), Fraction(0)],
    ]
    assert matmul(matmul(perm_s, m1), perm_s) == m2

    twists = [
        ("GL(1) scalar [3]", [[Fraction(3)]]),
        ("GL(2) Jordan [[2,1],[0,2]]", [[Fraction(2), Fraction(1)], [Fraction(0), Fraction(2)]]),
        (
            "GL(3) general [[1,2,0],[0,-3,1],[1,0,5]]",
            [
                [Fraction(1), Fraction(2), Fraction(0)],
                [Fraction(0), Fraction(-3), Fraction(1)],
                [Fraction(1), Fraction(0), Fraction(5)],
            ],
        ),
    ]

    print("=== FORM-22016 Spec Audit Quantitative Proof ===")
    print(f"Statement length: {len(spec_statement)} chars")
    print(f"Required LLC mathematical terms present: {len(found_terms)}/{len(required_terms)}")
    print("Catalog status='open' vs source 10.4007/annals.2011.173.3.12 (Gan-Takeda 2011 proof)")
    print("Verification mismatch: tier='tier1_formal' vs adapter='exact_numeric_verifier' (pending)")
    print("\n--- Exact Algebraic Counterexample (fractions.Fraction, zero approximation) ---")
    print("M1 = diag(1, -1, 2, -2) in GSp_4(Q) has similitude lambda(M1) = +2")
    print("M2 = diag(1, -1, -2, 2) in GSp_4(Q) has similitude lambda(M2) = -2")
    print("Since lambda is a group homomorphism, M1 and M2 are NOT conjugate in GSp_4(C).")
    print("Yet S * M1 * S^-1 = M2 in GL_4(Q), so all GL_r-twisted spinor L-factors match identically:")

    max_diff = Fraction(0)
    for label, b_mat in twists:
        p1 = charpoly_one_minus_x_a(kron(m1, b_mat))
        p2 = charpoly_one_minus_x_a(kron(m2, b_mat))
        diff = max(abs(a - b) for a, b in zip(p1, p2))
        if diff > max_diff:
            max_diff = diff
        print(f"  Twist {label}: degree={len(p1) - 1}, max_coeff_diff={diff}")

    assert max_diff == Fraction(0)
    print(f"\nResult: 0/{len(twists)} GL_r L-factor checks distinguish M1 from M2 (max_coeff_diff={max_diff}).")
    print("Conclusion: Unspecified LLC axioms + 'exact_numeric_verifier' escape hatch render FORM-22016 gameable.")


if __name__ == "__main__":
    main()
