from fractions import Fraction
import math


def mat_mul(a, b):
    rows, cols, inner = len(a), len(b[0]), len(b)
    return [
        [sum(a[i][k] * b[k][j] for k in range(inner)) for j in range(cols)]
        for i in range(rows)
    ]


def mat_t(a):
    return [[a[j][i] for j in range(len(a))] for i in range(len(a[0]))]


def mat_sub(a, b):
    return [[a[i][j] - b[i][j] for j in range(len(a[0]))] for i in range(len(a))]


def frob_sq(a):
    return sum(x * x for row in a for x in row)


def det_exact(m):
    n = len(m)
    if n == 1:
        return m[0][0]
    if n == 2:
        return m[0][0] * m[1][1] - m[0][1] * m[1][0]
    a = [[Fraction(x) for x in row] for row in m]
    sign = Fraction(1)
    det = Fraction(1)
    for col in range(n):
        piv = None
        for r in range(col, n):
            if a[r][col] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != col:
            a[col], a[piv] = a[piv], a[col]
            sign = -sign
        pv = a[col][col]
        det *= pv
        for r in range(col + 1, n):
            fac = a[r][col] / pv
            if fac != 0:
                for c in range(col, n):
                    a[r][c] -= fac * a[col][c]
    return sign * det


def symplectic_form(n):
    z = Fraction(0)
    one = Fraction(1)
    j = [[z for _ in range(2 * n)] for _ in range(2 * n)]
    for i in range(n):
        j[i][n + i] = one
        j[n + i][i] = -one
    return j


def audit_spec_metadata():
    spec = {
        "id": "FORM-20488",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20488",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "statement": (
            "Peer-reviewed open frontier (2018, 4 citations) in Mathematics > "
            "Dynamical Systems. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
    }
    tier_adapter_mismatch = (
        spec["tier"] == "tier1_formal" and spec["adapter"] == "exact_numeric_verifier"
    )
    has_pending_verifier = "pending" in spec["verifier_repo"]
    allows_numeric_bypass = "or exact algebraic/numeric" in spec["criteria"]
    print("[1] Metadata & Tier/Adapter Audit")
    print(f"    tier={spec['tier']} vs adapter={spec['adapter']} -> mismatch={tier_adapter_mismatch}")
    print(f"    criteria allows non-formal numeric bypass -> {allows_numeric_bypass}")
    print(f"    verifier_repo={spec['verifier_repo']} -> pending={has_pending_verifier}")
    print(f"    statement length={len(spec['statement'])} chars (zero equations/quantifiers)")


def audit_zero_approx_recurrence():
    j2 = symplectic_form(1)
    r = [
        [Fraction(3, 5), Fraction(-4, 5)],
        [Fraction(4, 5), Fraction(3, 5)],
    ]
    res_r = frob_sq(mat_sub(mat_mul(mat_t(r), mat_mul(j2, r)), j2))
    z0 = [Fraction(1), Fraction(0)]
    z = list(z0)
    exact_returns = 0
    min_sq_dist = None
    min_k = None
    steps = 300
    for k in range(1, steps + 1):
        z = [r[0][0] * z[0] + r[0][1] * z[1], r[1][0] * z[0] + r[1][1] * z[1]]
        dx = z[0] - z0[0]
        dy = z[1] - z0[1]
        sq = dx * dx + dy * dy
        if sq == 0:
            exact_returns += 1
        if min_sq_dist is None or sq < min_sq_dist:
            min_sq_dist = sq
            min_k = k
    min_dist_float = math.sqrt(float(min_sq_dist))
    print("[2] Exact Zero-Approximation vs Poincare Recurrence (Sp(2, Q))")
    print(f"    Symplectic residual ||R^T J R - J||_F^2 = {res_r} (exact rational)")
    print(f"    Exact zero-error returns in {steps} steps = {exact_returns} (Niven obstruction)")
    print(f"    Closest epsilon-return at k={min_k}: ||z_k - z_0||_2 = {min_dist_float:.6f} > 0")


def shadow_area_ratio(mat4):
    p = [
        [Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(1), Fraction(0)],
    ]
    m = mat_mul(p, mat4)
    g = mat_mul(m, mat_t(m))
    return det_exact(g)


def audit_camel_vs_volume_and_nonlinear():
    j4 = symplectic_form(2)
    s_diag = [
        [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(2), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(2), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(1, 2)],
    ]
    s_coupled = [
        [Fraction(1), Fraction(0), Fraction(1), Fraction(2)],
        [Fraction(0), Fraction(1), Fraction(2), Fraction(1)],
        [Fraction(0), Fraction(0), Fraction(1), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(1)],
    ]
    v_non_symp = [
        [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(2), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(1, 2), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(2)],
    ]
    print("[3] Symplectic Camel vs Volume-Preserving Squeezing in R^4")
    for name, mat in [
        ("S_diag (symplectic)", s_diag),
        ("S_coupled (symplectic)", s_coupled),
        ("V_nonsymp (SL(4,Q) volume-preserving)", v_non_symp),
    ]:
        det_v = det_exact(mat)
        symp_res = frob_sq(mat_sub(mat_mul(mat_t(mat), mat_mul(j4, mat)), j4))
        area_ratio_sq = shadow_area_ratio(mat)
        area_factor = math.sqrt(float(area_ratio_sq))
        print(
            f"    {name}: det={det_v}, symp_err={symp_res}, "
            f"(x1,p1)-shadow_area/pi={area_factor:.4f} (det_G={area_ratio_sq})"
        )

    def phi(x1, x2, p1, p2):
        return (
            x1,
            x2,
            p1 + 3 * x1 * x1 + x2 * x2,
            p2 + 2 * x1 * x2,
        )

    def dphi(x1, x2):
        return [
            [Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
            [Fraction(0), Fraction(1), Fraction(0), Fraction(0)],
            [Fraction(6) * x1, Fraction(2) * x2, Fraction(1), Fraction(0)],
            [Fraction(2) * x2, Fraction(2) * x1, Fraction(0), Fraction(1)],
        ]

    jac_0 = dphi(Fraction(0), Fraction(0))
    jac_1 = dphi(Fraction(1), Fraction(1))
    res_jac_1 = frob_sq(mat_sub(mat_mul(mat_t(jac_1), mat_mul(j4, jac_1)), j4))
    pt0 = (Fraction(0), Fraction(0), Fraction(1), Fraction(0))
    img0 = phi(*pt0)
    norm_diff_0 = sum(a * a for a in img0) - sum(a * a for a in pt0)
    pt1 = (Fraction(1), Fraction(1), Fraction(0), Fraction(0))
    img1 = phi(*pt1)
    norm_diff_1 = sum(a * a for a in img1) - sum(a * a for a in pt1)
    print("[4] Finite-Sample Overfitting on Nonlinear Symplectomorphism")
    print(f"    Dphi(0,0) == I_4 -> {jac_0 == [[Fraction(1 if i==k else 0) for k in range(4)] for i in range(4)]}; norm_change at (0,0,1,0) = {norm_diff_0}")
    print(f"    Dphi(1,1) symp_err = {res_jac_1} (exact symplectic), yet norm_change at (1,1,0,0) = {norm_diff_1}")


if __name__ == "__main__":
    audit_spec_metadata()
    audit_zero_approx_recurrence()
    audit_camel_vs_volume_and_nonlinear()
