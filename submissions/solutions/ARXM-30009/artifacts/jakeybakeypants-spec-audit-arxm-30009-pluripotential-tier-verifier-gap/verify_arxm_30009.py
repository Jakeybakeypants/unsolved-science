import fractions

Fraction = fractions.Fraction


def complex_det_2x2(h11, h12, h21, h22):
    p1_re = h11[0] * h22[0] - h11[1] * h22[1]
    p1_im = h11[0] * h22[1] + h11[1] * h22[0]
    p2_re = h12[0] * h21[0] - h12[1] * h21[1]
    p2_im = h12[0] * h21[1] + h12[1] * h21[0]
    return (p1_re - p2_re, p1_im - p2_im)


def hessian_log_norm_exact(z1_re, z1_im, z2_re, z2_im):
    # Exact complex Hessian of u(z) = (1/2) * log(|z1|^2 + |z2|^2) on C^2 minus {0}:
    # d_j dbar_k u = (1/2) * (delta_jk * r^2 - zbar_j * z_k) / r^4
    n1 = z1_re * z1_re + z1_im * z1_im
    n2 = z2_re * z2_re + z2_im * z2_im
    r2 = n1 + n2
    denom = Fraction(2) * r2 * r2
    h11 = (n2 / denom, Fraction(0))
    h22 = (n1 / denom, Fraction(0))
    h12 = (
        -(z1_re * z2_re + z1_im * z2_im) / denom,
        -(z1_re * z2_im - z1_im * z2_re) / denom,
    )
    h21 = (h12[0], -h12[1])
    return h11, h12, h21, h22


def main():
    spec = {
        "id": "ARXM-30009",
        "title": "Open problems in pluripotential theory",
        "statement": (
            "We propose a list of open problems in pluripotential theory "
            "partially motivated by their applications to complex differential "
            "geometry. The list includes both local questions as well as "
            "issues related to the compact complex manifold setting."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/arxm-30009",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via reproducible PR."
            ),
        },
    }

    stmt = spec["statement"]
    is_list_wrapper = "list of open problems" in stmt.lower()
    verifier_pending = "pending" in spec["verification"]["verifier_repo"]
    print(f"[Audit 1] Statement length: {len(stmt)} chars; multi-problem list wrapper: {is_list_wrapper}")
    print(f"[Audit 1] Verifier repo: {spec['verification']['verifier_repo']} (pending={verifier_pending})")

    # Bedford-Taylor singular potential u(z) = (1/2)*log(|z1|^2 + |z2|^2) on C^2:
    # Pointwise rational complex Hessian determinant vanishes identically away from 0,
    # yet globally (dd^c u)^2 = delta_0 (total mass 1 under dd^c = (i/pi) ddbar).
    sample_points = [
        (Fraction(1), Fraction(0), Fraction(1), Fraction(0)),
        (Fraction(1, 2), Fraction(1, 3), Fraction(3, 4), Fraction(-1, 5)),
        (Fraction(7, 11), Fraction(-2, 5), Fraction(1, 7), Fraction(5, 3)),
    ]
    max_pointwise_det = Fraction(0)
    for pt in sample_points:
        h11, h12, h21, h22 = hessian_log_norm_exact(*pt)
        det_re, det_im = complex_det_2x2(h11, h12, h21, h22)
        assert det_re == 0 and det_im == 0
        max_pointwise_det = max(max_pointwise_det, abs(det_re) + abs(det_im))

    print(
        f"[Audit 2] Pointwise exact rational complex Hessian det for u=(1/2)log|z|^2 "
        f"over {len(sample_points)} samples in Q^4 minus {{0}}: max |det| = {max_pointwise_det}"
    )
    print(
        "[Audit 2] True global Bedford-Taylor mass (dd^c u)^2 = delta_0 -> total mass = 1.0 != 0"
    )

    # IEEE-754 float64 precision collapse vs exact Fraction on nearly-degenerate psh Hessian
    eps_exact = Fraction(1, 10**16)
    det_exact = Fraction(1) * (Fraction(1) + eps_exact) - Fraction(1) * Fraction(1)
    eps_float = 1e-16
    det_float = 1.0 * (1.0 + eps_float) - 1.0 * 1.0
    print(
        f"[Audit 3] Nearly-degenerate psh Hessian (eps=1e-16): "
        f"exact det = {float(det_exact):.1e} (>0), float64 det = {det_float:.1e} (spurious 0)"
    )

    assert is_list_wrapper and verifier_pending
    assert max_pointwise_det == 0
    assert det_exact > 0 and det_float == 0.0
    print("CONCLUSION: Concrete spec loopholes verified for ARXM-30009.")


if __name__ == "__main__":
    main()
