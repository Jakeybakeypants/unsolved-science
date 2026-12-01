"""Spec audit repro for FORM-21164 (Hypercomplex Convexity).
Demonstrates with exact Fraction arithmetic (zero floats):
1. Exact finite numeric verification passes 100% on rational grids
   for a non-convex quaternionic set (tier1_formal vs exact_numeric_verifier).
2. Slice-wise convexity holds on every tested complex slice C_I while
   Euclidean R^4 convexity fails.
3. Left vs. right H-linear convexity diverge on H^2.
"""

from fractions import Fraction


def q_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2], a[3] + b[3])


def q_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2], a[3] - b[3])


def q_scale(c, a):
    return (c * a[0], c * a[1], c * a[2], c * a[3])


def q_mul(a, b):
    return (
        a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3],
        a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2],
        a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1],
        a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0],
    )


def q_conj(a):
    return (a[0], -a[1], -a[2], -a[3])


def q_norm2(a):
    return a[0] * a[0] + a[1] * a[1] + a[2] * a[2] + a[3] * a[3]


def q_inv(a):
    n2 = q_norm2(a)
    return q_scale(Fraction(1, 1) / n2, q_conj(a))


def audit_exact_numeric_vs_formal():
    center = (Fraction(1, 16), Fraction(0), Fraction(0), Fraction(0))
    r2_hole = Fraction(1, 4096)

    def in_omega1(q):
        for coord in q:
            if coord < -1 or coord > 1:
                return False
        return q_norm2(q_sub(q, center)) > r2_hole

    coords = [Fraction(-1, 2), Fraction(0), Fraction(1, 2)]
    grid = [
        (x0, x1, x2, x3)
        for x0 in coords
        for x1 in coords
        for x2 in coords
        for x3 in coords
        if in_omega1((x0, x1, x2, x3))
    ]
    ts = [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)]

    total_checks = 0
    passed_checks = 0
    for p in grid:
        for q in grid:
            for t in ts:
                mid = q_add(q_scale(1 - t, p), q_scale(t, q))
                total_checks += 1
                if in_omega1(mid):
                    passed_checks += 1

    p_ce = (Fraction(1, 32), Fraction(0), Fraction(0), Fraction(0))
    q_ce = (Fraction(3, 32), Fraction(0), Fraction(0), Fraction(0))
    m_ce = q_scale(Fraction(1, 2), q_add(p_ce, q_ce))

    assert in_omega1(p_ce) and in_omega1(q_ce) and not in_omega1(m_ce)
    return len(grid), total_checks, passed_checks, p_ce, q_ce, m_ce


def audit_slice_vs_euclidean_convexity():
    def in_omega2(q):
        r2 = q[1] * q[1] + q[2] * q[2] + q[3] * q[3]
        if q[0] * q[0] + r2 >= Fraction(4):
            return False
        return (q[1] * q[2] == 0) or (r2 < Fraction(1, 4))

    unit_imag_dirs = [
        (Fraction(1), Fraction(0), Fraction(0)),
        (Fraction(0), Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(0), Fraction(1)),
        (Fraction(3, 5), Fraction(4, 5), Fraction(0)),
        (Fraction(1, 3), Fraction(2, 3), Fraction(2, 3)),
        (Fraction(2, 7), Fraction(3, 7), Fraction(6, 7)),
        (Fraction(4, 9), Fraction(4, 9), Fraction(7, 9)),
        (Fraction(2, 15), Fraction(10, 15), Fraction(11, 15)),
    ]
    vals = [Fraction(k, 3) for k in range(-3, 4)]

    slice_checks = 0
    slice_passes = 0
    for u1, u2, u3 in unit_imag_dirs:
        assert u1 * u1 + u2 * u2 + u3 * u3 == 1
        pts = []
        for x in vals:
            for y in vals:
                q = (x, y * u1, y * u2, y * u3)
                if in_omega2(q):
                    pts.append(q)
        for a in pts:
            for b in pts:
                mid = q_scale(Fraction(1, 2), q_add(a, b))
                slice_checks += 1
                if in_omega2(mid):
                    slice_passes += 1

    q_i = (Fraction(0), Fraction(1), Fraction(0), Fraction(0))
    q_j = (Fraction(0), Fraction(0), Fraction(1), Fraction(0))
    m_ij = q_scale(Fraction(1, 2), q_add(q_i, q_j))

    assert in_omega2(q_i) and in_omega2(q_j) and not in_omega2(m_ij)
    return len(unit_imag_dirs), slice_checks, slice_passes, q_i, q_j, m_ij


def audit_left_vs_right_linearity():
    imag_i = (Fraction(0), Fraction(1), Fraction(0), Fraction(0))
    zero_q = (Fraction(0), Fraction(0), Fraction(0), Fraction(0))
    thresh = Fraction(1, 4)

    def in_omega3(z1, z2):
        if z1 == zero_q and z2 == zero_q:
            return True
        if z1 == zero_q:
            return False
        ratio = q_mul(q_inv(z1), z2)
        return q_norm2(q_sub(ratio, imag_i)) < thresh

    # Check L_left = {(q, q * i)}
    test_vals = [Fraction(-1), Fraction(0), Fraction(1, 2), Fraction(1)]
    left_pts = [
        (x0, x1, x2, x3)
        for x0 in test_vals
        for x1 in [Fraction(0), Fraction(1)]
        for x2 in [Fraction(0), Fraction(-1, 2)]
        for x3 in [Fraction(0)]
    ]
    left_total = len(left_pts)
    left_in = sum(1 for q in left_pts if in_omega3(q, q_mul(q, imag_i)))

    # Check L_right = {(q, i * q)} midpoint violation
    q1 = (Fraction(1), Fraction(0), Fraction(1, 10), Fraction(0))
    q2 = (Fraction(-1), Fraction(0), Fraction(1, 10), Fraction(0))
    qm = q_scale(Fraction(1, 2), q_add(q1, q2))

    z1_pair = (q1, q_mul(imag_i, q1))
    z2_pair = (q2, q_mul(imag_i, q2))
    zm_pair = (qm, q_mul(imag_i, qm))
    err_m = q_norm2(q_sub(q_mul(q_inv(zm_pair[0]), zm_pair[1]), imag_i))

    assert left_in == left_total
    assert in_omega3(*z1_pair) and in_omega3(*z2_pair) and not in_omega3(*zm_pair)
    return left_total, left_in, err_m


def main():
    n_grid, tot1, pass1, p_ce, q_ce, m_ce = audit_exact_numeric_vs_formal()
    n_slices, tot2, pass2, q_i, q_j, m_ij = audit_slice_vs_euclidean_convexity()
    left_tot, left_in, err_m = audit_left_vs_right_linearity()

    print("FORM-21164 Spec Audit Quantitative Repro")
    print("----------------------------------------")
    print(f"[1] exact_numeric_verifier loophole on tier1_formal:")
    print(f"    Grid points in H tested: {n_grid}")
    print(f"    Exact rational segment checks: {pass1}/{tot1} passed ({100.0 * pass1 / tot1:.2f}%)")
    print(f"    Exact continuous counterexample: p={p_ce}, q={q_ce} in Omega1, midpoint={m_ce} NOT in Omega1")
    print(f"[2] Ambiguous convexity (slice-wise C_I vs R^4 in H):")
    print(f"    Exact rational slices tested: {n_slices}")
    print(f"    Slice midpoint checks: {pass2}/{tot2} passed ({100.0 * pass2 / tot2:.2f}%)")
    print(f"    Global R^4 convexity counterexample: i={q_i}, j={q_j} in Omega2, (i+j)/2={m_ij} NOT in Omega2")
    print(f"[3] Ambiguous hypercomplex linearity (left vs right H-line in H^2):")
    print(f"    Left H-line L_left=(q, qi) containment: {left_in}/{left_tot} (100.00%)")
    print(f"    Right H-line L_right=(q, iq) midpoint failure: squared ratio error={err_m} (>= 1/4)")


if __name__ == "__main__":
    main()
