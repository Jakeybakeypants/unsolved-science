"""Spec audit repro for ARXM-30040: demonstrates multi-problem ambiguity, tier/verifier mismatch, and exact-numeric bypasses."""

from fractions import Fraction


SPEC = {
    "id": "ARXM-30040",
    "title": "Open problems on open algebraic varieties",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "statement": (
        "This report records a large number of open problems in Affine Algebraic Geometry "
        "that were proposed by participants in a Conference on Open Algebraic Varieties "
        "at the Centre de Recherches en Mathematiques in Montreal at December 1994."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/arxm-30040",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, "
        "submitted via reproducible PR."
    ),
    "source_url": "http://arxiv.org/abs/alg-geom/9506006v1",
}


# --- Exact multivariate polynomial arithmetic over Z[x, y, z] ---
def p3_clean(p):
    return {m: c for m, c in p.items() if c != 0}


def p3_add(a, b):
    res = dict(a)
    for m, c in b.items():
        res[m] = res.get(m, 0) + c
    return p3_clean(res)


def p3_sub(a, b):
    res = dict(a)
    for m, c in b.items():
        res[m] = res.get(m, 0) - c
    return p3_clean(res)


def p3_mul(a, b):
    res = {}
    for (i1, j1, k1), c1 in a.items():
        for (i2, j2, k2), c2 in b.items():
            m = (i1 + i2, j1 + j2, k1 + k2)
            res[m] = res.get(m, 0) + c1 * c2
    return p3_clean(res)


def p3_deriv(p, var_idx):
    res = {}
    for m, c in p.items():
        deg = m[var_idx]
        if deg > 0:
            nm = list(m)
            nm[var_idx] = deg - 1
            key = tuple(nm)
            res[key] = res.get(key, 0) + c * deg
    return p3_clean(res)


def p3_det3(mat):
    t0 = p3_mul(mat[0][0], p3_sub(p3_mul(mat[1][1], mat[2][2]), p3_mul(mat[1][2], mat[2][1])))
    t1 = p3_mul(mat[0][1], p3_sub(p3_mul(mat[1][0], mat[2][2]), p3_mul(mat[1][2], mat[2][0])))
    t2 = p3_mul(mat[0][2], p3_sub(p3_mul(mat[1][0], mat[2][1]), p3_mul(mat[1][1], mat[2][0])))
    return p3_add(p3_sub(t0, t1), t2)


def p3_compose(p, x_map, y_map, z_map):
    max_i = max((m[0] for m in p), default=0)
    max_j = max((m[1] for m in p), default=0)
    max_k = max((m[2] for m in p), default=0)
    xp = [{(0, 0, 0): 1}]
    for _ in range(max_i):
        xp.append(p3_mul(xp[-1], x_map))
    yp = [{(0, 0, 0): 1}]
    for _ in range(max_j):
        yp.append(p3_mul(yp[-1], y_map))
    zp = [{(0, 0, 0): 1}]
    for _ in range(max_k):
        zp.append(p3_mul(zp[-1], z_map))
    res = {}
    for (i, j, k), c in p.items():
        term = p3_mul(p3_mul(xp[i], yp[j]), zp[k])
        for m, tc in term.items():
            res[m] = res.get(m, 0) + c * tc
    return p3_clean(res)


# --- Exact bivariate polynomial arithmetic over Q[x, y] ---
def p2_clean(p):
    return {m: c for m, c in p.items() if c != 0}


def p2_add(a, b):
    res = dict(a)
    for m, c in b.items():
        res[m] = res.get(m, Fraction(0, 1)) + c
    return p2_clean(res)


def p2_sub(a, b):
    res = dict(a)
    for m, c in b.items():
        res[m] = res.get(m, Fraction(0, 1)) - c
    return p2_clean(res)


def p2_scale(a, s):
    return p2_clean({m: c * s for m, c in a.items()})


def p2_mul(a, b):
    res = {}
    for (i1, j1), c1 in a.items():
        for (i2, j2), c2 in b.items():
            m = (i1 + i2, j1 + j2)
            res[m] = res.get(m, Fraction(0, 1)) + c1 * c2
    return p2_clean(res)


def p2_deriv(p, var_idx):
    res = {}
    for m, c in p.items():
        deg = m[var_idx]
        if deg > 0:
            nm = list(m)
            nm[var_idx] = deg - 1
            key = tuple(nm)
            res[key] = res.get(key, Fraction(0, 1)) + c * deg
    return p2_clean(res)


def p2_compose(p, x_map, y_map):
    max_i = max((m[0] for m in p), default=0)
    max_j = max((m[1] for m in p), default=0)
    xp = [{(0, 0): Fraction(1, 1)}]
    for _ in range(max_i):
        xp.append(p2_mul(xp[-1], x_map))
    yp = [{(0, 0): Fraction(1, 1)}]
    for _ in range(max_j):
        yp.append(p2_mul(yp[-1], y_map))
    res = {}
    for (i, j), c in p.items():
        term = p2_mul(xp[i], yp[j])
        for m, tc in term.items():
            res[m] = res.get(m, Fraction(0, 1)) + c * tc
    return p2_clean(res)


def audit_structural_defects():
    stmt = SPEC["statement"]
    has_equation = any(ch in stmt for ch in "=<>+-*/^")
    has_multi_problem_phrase = "large number of open problems" in stmt.lower()
    has_disjunctive_bypass = (
        SPEC["tier"] == "tier1_formal"
        and SPEC["adapter"] == "exact_numeric_verifier"
        and " or exact algebraic/numeric verification" in SPEC["criteria"].lower()
    )
    verifier_pending = "pending" in SPEC["verifier_repo"]
    subfield_mismatch = (
        "Affine Algebraic Geometry" in stmt
        and "alg-geom" in SPEC["source_url"]
        and SPEC["subfield"] != "Algebraic Geometry"
    )
    return {
        "statement_chars": len(stmt),
        "has_equation": has_equation,
        "has_multi_problem_phrase": has_multi_problem_phrase,
        "has_disjunctive_bypass": has_disjunctive_bypass,
        "verifier_pending": verifier_pending,
        "subfield_mismatch": subfield_mismatch,
    }


def exploit_nagata_exact_algebraic():
    """Verify Nagata's 1972 wild automorphism in Z[x,y,z] with zero approximation."""
    x = {(1, 0, 0): 1}
    y = {(0, 1, 0): 1}
    z = {(0, 0, 1): 1}
    one = {(0, 0, 0): 1}

    w = p3_add(p3_mul(x, z), p3_mul(y, y))
    w2 = p3_mul(w, w)
    two_yw = p3_mul({(0, 0, 0): 2}, p3_mul(y, w))
    zw = p3_mul(z, w)
    zw2 = p3_mul(z, w2)

    sx = p3_sub(p3_sub(x, two_yw), zw2)
    sy = p3_add(y, zw)
    sz = z

    ix = p3_sub(p3_add(x, two_yw), zw2)
    iy = p3_sub(y, zw)
    iz = z

    jac = [[p3_deriv(f, v) for v in (0, 1, 2)] for f in (sx, sy, sz)]
    det_jac = p3_det3(jac)
    det_residual = p3_sub(det_jac, one)

    rx = p3_sub(p3_compose(ix, sx, sy, sz), x)
    ry = p3_sub(p3_compose(iy, sx, sy, sz), y)
    rz = p3_sub(p3_compose(iz, sx, sy, sz), z)
    return {
        "det_jacobian_terms": len(det_jac),
        "det_residual_terms": len(det_residual),
        "inverse_residual_terms": len(rx) + len(ry) + len(rz),
    }


def exploit_quadratic_bounded_degree():
    """Verify a bounded-degree 2D Jacobian map in Q[x,y] with zero approximation."""
    x = {(1, 0): Fraction(1, 1)}
    y = {(0, 1): Fraction(1, 1)}
    one = {(0, 0): Fraction(1, 1)}

    u = p2_add(p2_scale(x, Fraction(2, 1)), p2_scale(y, Fraction(3, 1)))
    u2 = p2_mul(u, u)
    fx = p2_add(x, u2)
    fy = p2_sub(y, p2_scale(u2, Fraction(2, 3)))

    gx = p2_sub(x, u2)
    gy = p2_add(y, p2_scale(u2, Fraction(2, 3)))

    j00, j01 = p2_deriv(fx, 0), p2_deriv(fx, 1)
    j10, j11 = p2_deriv(fy, 0), p2_deriv(fy, 1)
    det = p2_sub(p2_mul(j00, j11), p2_mul(j01, j10))
    det_err = p2_sub(det, one)

    rx = p2_sub(p2_compose(gx, fx, fy), x)
    ry = p2_sub(p2_compose(gy, fx, fy), y)
    return {
        "det_value": str(det.get((0, 0), Fraction(0, 1))),
        "det_residual_terms": len(det_err),
        "inverse_residual_terms": len(rx) + len(ry),
    }


def exploit_characteristic_ambiguity():
    """Show F(x) = x - x^p over F_p satisfies F'(x) == 1 mod p identically yet collapses all p points."""
    results = []
    for p in (2, 3, 5, 7, 11, 13):
        deriv_vals = {(1 - p * pow(a, p - 1)) % p for a in range(p)}
        image_vals = {(a - pow(a, p)) % p for a in range(p)}
        results.append((p, sorted(deriv_vals), len(image_vals)))
    return results


def main():
    struct = audit_structural_defects()
    nagata = exploit_nagata_exact_algebraic()
    quad = exploit_quadratic_bounded_degree()
    char_p = exploit_characteristic_ambiguity()

    print("=== ARXM-30040 SPEC AUDIT REPRO ===")
    print(f"1. Structural defects: {struct}")
    print(
        f"2. Exact Z[x,y,z] Nagata automorphism bypass: "
        f"det_residual={nagata['det_residual_terms']}, "
        f"inv_residual={nagata['inverse_residual_terms']}"
    )
    print(
        f"3. Exact Q[x,y] bounded-degree bypass: "
        f"det={quad['det_value']}, det_residual={quad['det_residual_terms']}, "
        f"inv_residual={quad['inverse_residual_terms']}"
    )
    print("4. Characteristic ambiguity F_p(x) = x - x^p (det_J == 1 mod p, image collapses to 1 point):")
    for p, dvals, img_size in char_p:
        print(f"   p={p:2d}: F'(a) mod p = {dvals}, |image(F_p)| = {img_size}/{p} (injective=False)")

    assert struct["has_multi_problem_phrase"] and not struct["has_equation"]
    assert struct["has_disjunctive_bypass"] and struct["verifier_pending"]
    assert struct["subfield_mismatch"]
    assert nagata["det_residual_terms"] == 0 and nagata["inverse_residual_terms"] == 0
    assert quad["det_residual_terms"] == 0 and quad["inverse_residual_terms"] == 0
    assert all(dvals == [1] and img_size == 1 for _, dvals, img_size in char_p)
    print("AUDIT CONFIRMED: All 4 specification loopholes reproduced with zero approximation.")


if __name__ == "__main__":
    main()
